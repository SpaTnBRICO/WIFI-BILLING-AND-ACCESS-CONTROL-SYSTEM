from django.shortcuts import render

# Create your views here.
def signin(request):
	return render(request, 'accounts/login.html', {})

def forgot_password(request):
	return render(request, 'accounts/forgot_password.html', {})

def otp_fill(request):
	return render(request, 'accounts/otp_fill.html', {})

def newpassword(request):
	return render(request, 'accounts/newpassword.html', {})