from django.urls import path
from . import views
app_name="tickets"
urlpatterns=[path("",views.ticket_list,name="list"),path("new/",views.ticket_create,name="create"),path("<int:pk>/",views.ticket_detail,name="detail"),path("<int:pk>/edit/",views.ticket_edit,name="edit"),path("<int:pk>/delete/",views.ticket_delete,name="delete"),path("<int:pk>/close/",views.ticket_close,name="close")]
