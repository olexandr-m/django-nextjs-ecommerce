from rest_framework import serializers


class ResendOtpSerializer(serializers.Serializer):
    pending_token = serializers.CharField()
