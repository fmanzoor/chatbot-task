from django.conf import settings
from rest_framework import exceptions, serializers
from .models import Trace

from google import genai
from google.genai import types

import datetime


class CategoryStatsSerializer(serializers.Serializer):
    name = serializers.SerializerMethodField()
    average_response_time = serializers.DecimalField(max_digits=7, decimal_places=3)
    count = serializers.IntegerField()

    def get_name(self, obj):
        if obj['category'] == 'ACC':
            return 'Account Access'
        elif obj['category'] == 'BIL':
            return 'Billing'
        elif obj['category'] == 'CAN':
            return 'Cancellation'
        elif obj['category'] == 'GEN':
            return 'General Inquiry'
        elif obj['category'] == 'REF':
            return 'Refund'
        else:
            return 'Unclassified'


class StatsSerializer(serializers.Serializer):
    categories = CategoryStatsSerializer(many=True)
    count = serializers.SerializerMethodField()
    average_response_time = serializers.SerializerMethodField()

    def get_count(self, obj):
        self.total = 0
        for c in obj['categories']:
            self.total += c['count']
        return self.total

    def get_average_response_time(self, obj):
        self.total_time = 0
        for c in obj['categories']:
            self.total_time += (c['count'] * c['average_response_time'])
        if self.total_time > 0:
            return self.total_time/self.total
        else:
            return 0


class TraceGETSerializer(serializers.ModelSerializer):
    category = serializers.SerializerMethodField()
    timestamp = serializers.SerializerMethodField()

    def get_category(self, obj):
        if obj.category == 'ACC':
            return 'Account Access'
        elif obj.category == 'BIL':
            return 'Billing'
        elif obj.category == 'CAN':
            return 'Cancellation'
        elif obj.category == 'GEN':
            return 'General Inquiry'
        elif obj.category == 'REF':
            return ('Refund')

    def get_timestamp(self, obj):
        if obj.timestamp:
            return obj.timestamp.strftime("%Y/%m/%d %H:%M:%S")

    class Meta:
        fields = "__all__"
        model = Trace


class TracePOSTSerializer(serializers.ModelSerializer):

    def get_response_time(self):
        self.response_time = ((datetime.datetime.now() - self.context.get('timestamp')).total_seconds() * 1000)

    def get_response(self, validated_data):
        client = genai.Client(api_key=settings.AI_AGENT_KEY)
        try:
            response = client.models.generate_content(
                model=settings.AI_AGENT_MODEL,
                config=types.GenerateContentConfig(
                    system_instruction="You are {}, a hard working chat support agent at ACME SaaS corporation who " +
                                       "strives to maximise customer retention for ACME SaaS".format(settings.AI_AGENT_PERSONA)
                ),
                contents=validated_data['user_message']
            )
            self.get_response_time()
            return response.text
        except genai.errors.ClientError as error:
            raise exceptions.ParseError({"error": error.message}, code=error.details["error"]["code"])

    def get_category(self, validated_data):
        client = genai.Client(api_key=settings.AI_AGENT_KEY)
        try:
            response = client.models.generate_content(
                model=settings.AI_AGENT_MODEL,
                config=types.GenerateContentConfig(
                    system_instruction="You are front desk agent at ACME SaaS Corp. and you have to route incoming " +
                    "queries to various specialists. Invoices, payment methods, subscriptions, discounts, etc. are " +
                    "for billing specialist; refund, product return, charge dispute, money back, duplicate payments, " +
                    "etc. are for the refund specialist; login, password, account lockout, MFA, member addition or "+
                    "removal, etc. are for the account specialist; account closure, plan downgrade, cancellation, " +
                    "are for the cancellation specialist, and the remainder are for the general specialist. Try your " +
                    "best to not lose any customer and route to cancellation specialist only if inevitable, and just " +
                    "say the specialist"
                ), contents=validated_data['user_message']
            )

            if "billing" in response.text.lower():
                return "BIL"
            elif "account" in response.text.lower():
                return "ACC"
            elif "cancel" in response.text.lower():
                return "CAN"
            elif "refund" in response.text.lower():
                return "REF"
            else:
                return "GEN"
        except genai.errors.ClientError as error:
            raise exceptions.ParseError({"error": error.message}, code=error.details["error"]["code"])

    def create(self, validated_data):
        trace = Trace.objects.create(user_message=validated_data['user_message'], bot_response=self.get_response(validated_data),
                                     category=self.get_category(validated_data), timestamp=self.context.get('timestamp'),
                                     response_time_ms=self.response_time)
        return trace

    class Meta:
        model = Trace
        fields = '__all__'
