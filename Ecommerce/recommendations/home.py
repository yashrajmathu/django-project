from django.shortcuts import render

class Index:
    def show(self, request):
        return render(request, 'index.html')  # Ensure 'index.html' exists
