from rest_framework import serializers
from .models import Event, Startup, Founder, Investor, Partner, News, User

class EventSerializer(serializers.ModelSerializer):
    class Meta:
        model = Event
        fields = '__all__'

class StartupSerializer(serializers.ModelSerializer):
    class Meta:
        model = Startup
        fields = '__all__'

    def create(self, validated_data):
        founders_data = validated_data.pop('founders')
        if not founders_data:
            raise serializers.ValidationError("A startup must have at least one founder.")
        
        startup = Startup.objects.create(**validated_data)
        
        for founder_data in founders_data:
            founder = Founder.objects.create(**founder_data)
            startup.founders.add(founder)
        
        return startup

class FounderSerializer(serializers.ModelSerializer):
    class Meta:
        model = Founder
        fields = '__all__'

class InvestorSerializer(serializers.ModelSerializer):
    class Meta:
        model = Investor
        fields = '__all__'

class PartnerSerializer(serializers.ModelSerializer):
    class Meta:
        model = Partner
        fields = '__all__'

class NewsSerializer(serializers.ModelSerializer):
    class Meta:
        model = News
        fields = '__all__'

class UserSerializer(serializers.ModelSerializer):
    class Meta:
        model = User
        fields = ('email', 'first_name', 'last_name', 'role', 'password', 'image')
        extra_kwargs = {
            'password': {'write_only': True}
        }

    def create(self, validated_data):
        user = User.objects.create_user(**validated_data)
        return user
    def delete(self, validated_data):
        user = User.objects.delete_user(**validated_data)
        return user
        