from django.shortcuts import render, get_object_or_404, redirect
from django.db.models import ProtectedError
from django.views.generic import ListView, DetailView, DeleteView, CreateView, UpdateView
from django.urls import reverse_lazy
from .models import Entreprise
from .forms import EntrepriseForm, InscriptionForm

# Create your views here.
def listEntreprises(request):
    entreprises = Entreprise.objects.all()
    return render(request, 'entreprise/list.html', {"liste": entreprises})

def detailEntreprise(request, pk):
    entreprise = get_object_or_404(Entreprise, pk=pk)
    return render(request, 'entreprise/details.html', {"entreprise": entreprise})

def deleteEntreprise(request, pk):
    entreprise = get_object_or_404(Entreprise, pk=pk)
    if request.method == "POST":
        try:
            entreprise.delete()
            return redirect('entreprise:list')
        except ProtectedError:
            return render(request, 'entreprise/delete.html', {"entreprise": entreprise,
                "erreur": "Suppression impossible : des offres sont liées à cet élément."})
    return render(request, 'entreprise/delete.html', {"entreprise": entreprise})

class Entreprise_list(ListView):
    model = Entreprise
    template_name = 'entreprise/list.html'
    context_object_name = 'liste'

class Entreprise_detail(DetailView):
    model = Entreprise
    template_name = 'entreprise/details.html'
    context_object_name = 'entreprise'

class Entreprise_delete(DeleteView):
    model = Entreprise
    template_name = 'entreprise/delete.html'
    context_object_name = 'entreprise'
    success_url = reverse_lazy('entreprise:entreprise_list')

    def form_valid(self, form):
        try:
            return super().form_valid(form)
        except ProtectedError:
            return self.render_to_response(self.get_context_data(
                erreur="Suppression impossible : des offres sont liées à cet élément."))

class EntrepriseCreateView(CreateView):
    model = Entreprise
    template_name = 'entreprise/form.html'
    form_class = EntrepriseForm
    success_url = reverse_lazy('entreprise:entreprise_list')

class EntrepriseUpdateView(UpdateView):
    model = Entreprise
    template_name = 'entreprise/form.html'
    form_class = EntrepriseForm
    success_url = reverse_lazy('entreprise:entreprise_list')

def inscriptionView(request):
    if request.method == 'POST':
        form = InscriptionForm(request.POST)
        if form.is_valid():
            form.save()
            return redirect('login')  # Redirige vers la page de connexion après l'inscription
    else:
        form = InscriptionForm()
    return render(request, 'inscription.html', {'form': form})