import requests
from django.conf import settings
from django.core.management.base import BaseCommand
from core.models import Startup, Investor, Partner, Event, News, User, Founder
from django.utils.dateparse import parse_datetime
from django.utils.timezone import make_aware
from django.core.files.base import ContentFile
from django.db.models.signals import post_save
from core.models import create_user_profile


def parse_date(value):
    if not value:
        return None
    dt = parse_datetime(value)
    if dt and dt.tzinfo is None:
        return make_aware(dt)
    return dt


class Command(BaseCommand):
    help = "Synchronize data from external JEB API"

    def fetch_data(self, endpoint):
        url = f"{settings.API_BASE_URL}/{endpoint}"
        headers = {
            "X-Group-Authorization": f"{settings.API_KEY}",
            "Accept": "application/json",
        }
        response = requests.get(url, headers=headers)
        response.raise_for_status()
        return response.json()

    def handle(self, *args, **kwargs):
        self.stdout.write(self.style.NOTICE("Starting synchronization..."))

        post_save.disconnect(create_user_profile, sender=User)

        self.sync_users()
        self.sync_startups()
        self.sync_investors()
        self.sync_partners()
        self.sync_events()
        self.sync_news()

        post_save.connect(create_user_profile, sender=User)

        self.stdout.write(self.style.SUCCESS("Synchronization completed."))

    def sync_startups(self):
        data = self.fetch_data("startups")
        for item in data:
            try:
                details = self.fetch_data(f"startups/{item['id']}")
            except requests.HTTPError as e:
                self.stdout.write(self.style.WARNING(
                    f"Can't get startup details {item['id']}: {e}"
                ))
                details = item 

            startup_obj, created = Startup.objects.update_or_create(
                external_id=details["id"],
                defaults={
                    "name": details.get("name", item["name"]),
                    "legal_status": details.get("legal_status", item.get("legal_status")),
                    "address": details.get("address", item.get("address")),
                    "email": details.get("email", item.get("email")),
                    "phone": details.get("phone", item.get("phone")),
                    "created_at": parse_date(details.get("created_at")),
                    "description": details.get("description") or "",
                    "website_url": details.get("website_url"),
                    "social_media_url": details.get("social_media_url"),
                    "project_status": details.get("project_status"),
                    "needs": details.get("needs"),
                    "sector": details.get("sector", item.get("sector")),
                    "maturity": details.get("maturity", item.get("maturity")),
                }
            )

            for f in details.get("founders", []):
                name = f.get("name")
                f_name = name.split(" ")[0] if " " in name else name
                l_name = name.split(" ")[1] if " " in name else ""
            
                linked_user = User.objects.filter(first_name=f_name, last_name=l_name).first()

                founder_obj, _ = Founder.objects.get_or_create(
                    user=linked_user,
                    defaults={"name": name}
                )

                startup_obj.founders.add(founder_obj)


        self.stdout.write(self.style.SUCCESS(f"{len(data)} startups synchronized."))

    def sync_investors(self):
        data = self.fetch_data("investors")
        for item in data:
            Investor.objects.update_or_create(
                external_id=item["id"],
                defaults={
                    "name": item["name"],
                    "legal_status": item.get("legal_status"),
                    "address": item.get("address"),
                    "email": item.get("email"),
                    "phone": item.get("phone"),
                    "description": item.get("description"),
                    "investor_type": item.get("investor_type"),
                    "investment_focus": item.get("investment_focus"),
                }
            )
        self.stdout.write(self.style.SUCCESS(f"{len(data)} investors synchronized."))

    def sync_partners(self):
        data = self.fetch_data("partners")
        for item in data:
            Partner.objects.update_or_create(
                external_id=item["id"],
                defaults={
                    "name": item["name"],
                    "legal_status": item.get("legal_status"),
                    "address": item.get("address"),
                    "email": item.get("email"),
                    "phone": item.get("phone"),
                    "description": item.get("description"),
                    "partnership_type": item.get("partnership_type"),
                }
            )
        self.stdout.write(self.style.SUCCESS(f"{len(data)} partners synchronized."))

    def sync_events(self):
        data = self.fetch_data("events")
        for item in data:
            event_obj, created = Event.objects.update_or_create(
                external_id=item["id"],
                defaults={
                    "name": item["name"],
                    "date": parse_date(item.get("dates")),
                    "location": item.get("location"),
                    "description": item.get("description"),
                    "event_type": item.get("event_type"),
                    "target_audience": item.get("target_audience"),
                }
            )

            try:
                image_response = requests.get(
                    f"{settings.API_BASE_URL}/events/{item['id']}/image",
                    headers={"X-Group-Authorization": f"{settings.API_KEY}"},
                    stream=True
                )
                if image_response.status_code == 200:
                    filename = f"event_{event_obj.id}.jpg"
                    event_obj.image.save(filename, ContentFile(image_response.content), save=True)
            except requests.HTTPError:
                self.stdout.write(self.style.WARNING(f"Image not found for event {event_obj.name}"))

        self.stdout.write(self.style.SUCCESS(f"{len(data)} events synchronized."))

    def sync_news(self):
        data = self.fetch_data("news")
        for item in data:
            news_detail = self.fetch_data(f"news/{item['id']}")
            news_obj, created = News.objects.update_or_create(
                external_id=news_detail["id"],
                defaults={
                    "title": news_detail["title"],
                    "news_date": parse_date(news_detail.get("news_date")),
                    "location": news_detail.get("location"),
                    "category": news_detail.get("category"),
                    "description": news_detail.get("description") or "",
                }
            )

            if news_detail.get("startup_id"):
                startup = Startup.objects.filter(external_id=news_detail["startup_id"]).first()
                if startup:
                    news_obj.startup = startup
                    news_obj.save()

            try:
                image_response = requests.get(
                    f"{settings.API_BASE_URL}/news/{news_detail['id']}/image",
                    headers={"X-Group-Authorization": f"{settings.API_KEY}"},
                    stream=True
                )
                if image_response.status_code == 200:
                    filename = f"news_{news_obj.id}.jpg"
                    news_obj.image.save(filename, ContentFile(image_response.content), save=True)
            except requests.HTTPError:
                self.stdout.write(self.style.WARNING(f"Image not found for news {news_obj.title}"))

        self.stdout.write(self.style.SUCCESS(f"{len(data)} news synchronized."))

    def sync_users(self):
        data = self.fetch_data("users")
        for item in data:
            user, created = User.objects.update_or_create(
                external_id=item["id"],
                email=item["email"],
                defaults={
                    "first_name": item["name"].split(" ")[0] if " " in item["name"] else item["name"],
                    "last_name": item["name"].split(" ")[1] if " " in item["name"] else "",
                    "role": item["role"],
                }
            )

            try:
                image_response = requests.get(
                    f"{settings.API_BASE_URL}/users/{item['id']}/image",
                    headers={"X-Group-Authorization": f"{settings.API_KEY}"},
                    stream=True
                )
                if image_response.status_code == 200:
                    filename = f"user_{user.id}.jpg"
                    user.image.save(filename, ContentFile(image_response.content), save=True)
            except requests.HTTPError:
                self.stdout.write(self.style.WARNING(f"Image not found for user {user.email}"))

        self.stdout.write(self.style.SUCCESS(f"{len(data)} users synchronized."))
