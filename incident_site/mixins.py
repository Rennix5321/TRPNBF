class DataMixin:
    title_page = ""
    paginate_by = 10

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context["page_title"] = self.title_page or str(self.object)
        context["section"] = self.request.resolver_match.url_name
        return context
