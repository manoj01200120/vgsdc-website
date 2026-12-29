from wagtail.users.views.users import CreateView, EditView, UserViewSet


class HideSuperuserField:
    """Only a superuser may grant superuser status. Others never see or submit the field."""

    def get_form(self, form_class=None):
        form = super().get_form(form_class)
        if not self.request.user.is_superuser:
            form.fields.pop("is_superuser", None)
        return form


class StaffCreateView(HideSuperuserField, CreateView):
    pass


class StaffEditView(HideSuperuserField, EditView):
    pass


class StaffUserViewSet(UserViewSet):
    add_view_class = StaffCreateView
    edit_view_class = StaffEditView
