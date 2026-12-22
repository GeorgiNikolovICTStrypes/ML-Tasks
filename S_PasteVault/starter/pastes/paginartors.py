'''
A module to contain all paginators in the pastes directory
'''
from rest_framework.pagination import PageNumberPagination
from rest_framework.exceptions import ValidationError
from rest_framework.response import Response
class BasicPaginator(PageNumberPagination):
    """
    Basic pagination class that inherits the base PageNumberPagination class
    sets page_size, page_size_query_param, max_page_size attributes
    """
    page_size = 5
    page_size_query_param = 'page_size'
    max_page_size = 50

    def get_page_number(self, request, pagiator):
        raw_page = request.query_params.get(self.page_query_param)
        if raw_page is None:
            return 1

        try:
            page = int(raw_page)
        except (TypeError,ValueError) :
            raise ValidationError({"ERROR_CODE":"Must be a positive integer"})

        if page < 1:
            raise ValidationError({"ERROR_CODE":"Page size must be atleast 1"})

        return page

    def get_page_size(self,request):
        raw_size = request.query_params.get(self.page_size_query_param)
        if raw_size is None:
            return self.page_size

        try:
            size = int(raw_size)
        except (TypeError,ValueError):
            raise ValidationError({self.page_size_query_param:"Must be an integer"})

        if not (1<= size <= 50):
            raise ValidationError({self.page_size_query_param:"Must be between 1 and 50"})

        return size

    def paginate_queryset(self, queryset, request, view=None):
        page_rows = super().paginate_queryset(queryset, request, view= view)
        if page_rows is None:
            self._resolved_page = self.page.number
            self._resolved_page_size = self.get_page_size(request)
        return page_rows

    def get_paginated_response(self, data):
        return Response({
            "page":getattr(self, "_resolved_page",1),
            "count": self.page.paginator.count,
            "results":data
        })