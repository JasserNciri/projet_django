from django.shortcuts import render, get_object_or_404, redirect
from django.db.models import ProtectedError
from django.views.generic import ListView, DetailView, DeleteView, CreateView, UpdateView
from django.urls import reverse_lazy
from .models import Vehicule

# Create your views here.
def listVehicules(request):
    vehicules = Vehicule.objects.all()
    return render(request, 'vehicule/list.html', {"liste": vehicules})

def detailVehicule(request, pk):
    vehicule = get_object_or_404(Vehicule, pk=pk)
    return render(request, 'vehicule/details.html', {"vehicule": vehicule})

def deleteVehicule(request, pk):
    vehicule = get_object_or_404(Vehicule, pk=pk)
    if request.method == "POST":
        try:
            vehicule.delete()
            return redirect('vehicule:list')
        except ProtectedError:
            return render(request, 'vehicule/delete.html', {"vehicule": vehicule,
                "erreur": "Suppression impossible : des offres sont liées à cet élément."})
    return render(request, 'vehicule/delete.html', {"vehicule": vehicule})

class Vehicule_list(ListView):
    model = Vehicule
    template_name = 'vehicule/list.html'
    context_object_name = 'liste'

class Vehicule_detail(DetailView):
    model = Vehicule
    template_name = 'vehicule/details.html'
    context_object_name = 'vehicule'

class Vehicule_delete(DeleteView):
    model = Vehicule
    template_name = 'vehicule/delete.html'
    context_object_name = 'vehicule'
    success_url = reverse_lazy('vehicule:vehicule_list')

    def form_valid(self, form):
        try:
            return super().form_valid(form)
        except ProtectedError:
            return self.render_to_response(self.get_context_data(
                erreur="Suppression impossible : des offres sont liées à cet élément."))

class VehiculeCreateView(CreateView):
    model = Vehicule
    template_name = 'vehicule/form.html'
    fields = ['immatriculation', 'type_vehicule', 'capacite_kg', 'disponibilite', 'proprietaire']
    success_url = reverse_lazy('vehicule:vehicule_list')

class VehiculeUpdateView(UpdateView):
    model = Vehicule
    template_name = 'vehicule/form.html'
    fields = ['immatriculation', 'type_vehicule', 'capacite_kg', 'disponibilite', 'proprietaire']
    success_url = reverse_lazy('vehicule:vehicule_list')
