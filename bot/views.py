from django.conf import settings
from django.db.models import Avg, Count
from django.views.generic.base import TemplateView

from rest_framework import status
from rest_framework.response import Response
from rest_framework.viewsets import ModelViewSet
from rest_framework.views import APIView

from .models import Trace
from .serializers import CategoryStatsSerializer, StatsSerializer, TraceGETSerializer, TracePOSTSerializer

import datetime


class HomeView(TemplateView):
    template_name = 'chatbot/home.html'


class ChatView(TemplateView):
    template_name = 'chatbot/chat.html'

    def get_context_data(self, **kwargs):
        ctx = super().get_context_data(**kwargs)
        ctx['agentName'] = settings.AI_AGENT_PERSONA
        return ctx


class AnalyticsView(APIView):

    def post(self, request):
        return Response({'status': 'error', 'message': 'POST not allowed!'}, status=status.HTTP_405_METHOD_NOT_ALLOWED)

    def get(self, request):
        stats = Trace.objects.values('category').distinct().annotate(
            count=Count('category'), average_response_time=Avg('response_time_ms')
        )
        serializer = StatsSerializer({'categories': stats})
        return Response(serializer.data, status=status.HTTP_200_OK)


class TraceViewSet(ModelViewSet):
    queryset = Trace.objects.all().order_by('-timestamp')

    def get_serializer_class(self):
        if self.request.method == 'GET':
            return TraceGETSerializer
        return TracePOSTSerializer

    def get_serializer_context(self):
        ctx = super().get_serializer_context()
        ctx.update({'timestamp': datetime.datetime.now()})
        return ctx

    def get_queryset(self):
        self.queryset = Trace.objects.all().order_by('-timestamp')
        cat = self.request.query_params.get('category', None)
        print(cat)

        if cat:
            self.queryset.filter(category=cat)

        return self.queryset
