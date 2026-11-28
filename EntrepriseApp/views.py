from django.shortcuts import render, get_object_or_404, redirect
from django.db.models import ProtectedError
from django.views.generic import ListView, DetailView, DeleteView, CreateView, UpdateView
from django.urls import reverse_lazy
from .models import Entreprise
from django.contrib import messages
from django.contrib.auth import logout
from django.contrib.auth.decorators import login_required
from django.contrib.auth.mixins import LoginRequiredMixin, UserPassesTestMixin
from django.core.exceptions import PermissionDenied
from .forms import EntrepriseForm, InscriptionForm, ProfilForm


class GerantRequiredMixin(LoginRequiredMixin, UserPassesTestMixin):
    """Seul le gérant de l'entreprise peut la modifier ou la supprimer."""
    def test_func(self):
        return self.get_object().gerant_id == self.request.user.pk


# Create your views here.
def listEntreprises(request):
    entreprises = Entreprise.objects.all()
    return render(request, 'entreprise/list.html', {"liste": entreprises})

def detailEntreprise(request, pk):
    entreprise = get_object_or_404(Entreprise, pk=pk)
    return render(request, 'entreprise/details.html', {"entreprise": entreprise})

@login_required
def deleteEntreprise(request, pk):
    entreprise = get_object_or_404(Entreprise, pk=pk)
    if entreprise.gerant_id != request.user.pk:
        raise PermissionDenied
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

class Entreprise_delete(GerantRequiredMixin, DeleteView):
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

class EntrepriseCreateView(LoginRequiredMixin, CreateView):
    model = Entreprise
    template_name = 'entreprise/form.html'
    form_class = EntrepriseForm
    success_url = reverse_lazy('profil')

    def dispatch(self, request, *args, **kwargs):
        if request.user.is_authenticated and hasattr(request.user, 'entreprise'):
            messages.error(request, "Vous gérez déjà une entreprise.")
            return redirect('profil')
        return super().dispatch(request, *args, **kwargs)

    def form_valid(self, form):
        form.instance.gerant = self.request.user
        return super().form_valid(form)

class EntrepriseUpdateView(GerantRequiredMixin, UpdateView):
    model = Entreprise
    template_name = 'entreprise/form.html'
    form_class = EntrepriseForm
    success_url = reverse_lazy('profil')

def inscriptionView(request):
    if request.method == 'POST':
        form = InscriptionForm(request.POST)
        if form.is_valid():
            form.save()
            return redirect('login')  # Redirige vers la page de connexion après l'inscription
    else:
        form = InscriptionForm()
    return render(request, 'inscription.html', {'form': form})


@login_required
def profilView(request):
    entreprise = getattr(request.user, 'entreprise', None)
    return render(request, 'profil/profil.html', {'entreprise': entreprise})


@login_required
def profilUpdateView(request):
    form = ProfilForm(request.POST or None, instance=request.user)
    if request.method == 'POST' and form.is_valid():
        form.save()
        messages.success(request, "Profil mis à jour.")
        return redirect('profil')
    return render(request, 'profil/form.html', {'form': form})


@login_required
def profilDeleteView(request):
    if request.method == 'POST':
        user = request.user
        logout(request)
        user.delete()
        return redirect('login')
    return render(request, 'profil/delete.html')
