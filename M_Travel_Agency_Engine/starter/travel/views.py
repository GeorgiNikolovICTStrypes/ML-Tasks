"""The Location resource is the completed contract example; other resources are exercises."""
from django.db.models.deletion import ProtectedError
from rest_framework.response import Response
from rest_framework.views import APIView
from rest_framework.generics import get_object_or_404
from .models import Location
from .serializers import LocationSerializer, LocationUpdateSerializer

class LocationsCollection(APIView):
    def get(self,request):
        return Response(LocationSerializer(Location.objects.order_by('id'),many=True).data)
    def post(self,request):
        serializer=LocationSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        location=serializer.save()
        return Response(LocationSerializer(location).data,status=200)
    def put(self,request):
        serializer=LocationUpdateSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        location=get_object_or_404(Location,pk=serializer.validated_data['id'])
        updated=LocationSerializer(instance=location,data=request.data,partial=False)
        updated.is_valid(raise_exception=True)
        return Response(LocationSerializer(updated.save()).data,status=200)

class LocationDetail(APIView):
    def get(self,request,**kwargs):
        return Response(LocationSerializer(get_object_or_404(Location,pk=kwargs['location_id'])).data)
    def delete(self,request,**kwargs):
        location=get_object_or_404(Location,pk=kwargs['location_id'])
        if location.holidays.exists():
            return Response({'code':'LOCATION_IN_USE','detail':'Location is used by a holiday.'},status=409)
        try: location.delete()
        except ProtectedError:
            return Response({'code':'LOCATION_IN_USE','detail':'Location is used by a holiday.'},status=409)
        return Response(True,status=200)

class ExamCollection(APIView):
    def get(self,request,*args,**kwargs): return Response({'code':'NOT_IMPLEMENTED'},status=501)
    def post(self,request,*args,**kwargs): return Response({'code':'NOT_IMPLEMENTED'},status=501)
    def put(self,request,*args,**kwargs): return Response({'code':'NOT_IMPLEMENTED'},status=501)
class ExamDetail(APIView):
    def get(self,request,*args,**kwargs): return Response({'code':'NOT_IMPLEMENTED'},status=501)
    def delete(self,request,*args,**kwargs): return Response({'code':'NOT_IMPLEMENTED'},status=501)
class HolidaysCollection(ExamCollection): pass
class HolidayDetail(ExamDetail): pass
class ReservationsCollection(ExamCollection): pass
class ReservationDetail(ExamDetail): pass
class RouteOptimizerView(APIView):
    def post(self,request): return Response({'code':'NOT_IMPLEMENTED'},status=501)
