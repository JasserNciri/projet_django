from django.shortcuts import render, get_object_or_404, redirect
from django.db.models import ProtectedError
from django.views.generic import ListView, DetailView, DeleteView, CreateView, UpdateView
from django.urls import reverse_lazy
from .models import Offre

# Create your views here.
def listOffres(request):
    offres = Offre.objects.all()
    return render(request, 'offre/list.html', {"liste": offres})

def detailOffre(request, pk):
    offre = get_object_or_404(Offre, pk=pk)
    return render(request, 'offre/details.html', {"offre": offre})

def deleteOffre(request, pk):
    offre = get_object_or_404(Offre, pk=pk)
    if request.method == "POST":
        try:
            offre.delete()
            return redirect('offre:list')
        except ProtectedError:
            return render(request, 'offre/delete.html', {"offre": offre,
                "erreur": "Suppression impossible : des offres sont liées à cet élément."})
    return render(request, 'offre/delete.html', {"offre": offre})

class Offre_list(ListView):
    model = Offre
    template_name = 'offre/list.html'
    context_object_name = 'liste'

class Offre_detail(DetailView):
    model = Offre
    template_name = 'offre/details.html'
    context_object_name = 'offre'

class Offre_delete(DeleteView):
    model = Offre
    template_name = 'offre/delete.html'
    context_object_name = 'offre'
    success_url = reverse_lazy('offre:offre_list')

    def form_valid(self, form):
        try:
            return super().form_valid(form)
        except ProtectedError:
            return self.render_to_response(self.get_context_data(
                erreur="Suppression impossible : des offres sont liées à cet élément."))

class OffreCreateView(CreateView):
    model = Offre
    template_name = 'offre/form.html'
    fields = ['prix', 'delai_jours', 'statut', 'expedition', 'transporteur', 'vehicule']
    success_url = reverse_lazy('offre:offre_list')

class OffreUpdateView(UpdateView):
    model = Offre
    template_name = 'offre/form.html'
    fields = ['prix', 'delai_jours', 'statut', 'expedition', 'transporteur', 'vehicule']
    success_url = reverse_lazy('offre:offre_list')
