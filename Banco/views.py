from django.shortcuts import render, redirect
from .forms import ClienteForm, CuentaForm, TransaccionForm
from Administracion.models import *
from django.contrib import messages
from decimal import Decimal


def registrar_cliente(request):

    form = ClienteForm(request.POST or None)

    if form.is_valid():
        form.save()
        return redirect('registrar_clientes')

    return render(request, 'registro_clientes.html', {'form': form})


def registrar_cuenta(request):

    form = CuentaForm(request.POST or None)

    if form.is_valid():
        form.save()
        return redirect('registrar_cuentas')

    return render(request, 'registro_cuentas.html', {'form': form})


def registrar_transaccion(request):

    form = TransaccionForm(request.POST or None)

    if form.is_valid():

        form.save()
        datos = form.cleaned_data

        cuenta = Cuenta.objects.get(numero_cuenta=datos["cuenta"])
        if(datos['tipo'] == 'deposito'):
            cuenta.saldo = cuenta.saldo + Decimal(datos['monto'])
        elif (datos['tipo'] == 'retiro'):
            cuenta.saldo = cuenta.saldo - Decimal(datos['monto'])
        
        cuenta.save()
        
        return redirect('registrar_transaccion')

    return render(request, 'registro_transaccion.html', {'form': form})

def consultas(request):

    clientes = Cliente.objects.all()

    return render(request,'consultas.html',{'clientes':clientes})


def ver_cuentas_cliente(request,dpi_cliente):

    cliente = Cliente.objects.prefetch_related('cuentas').get(dpi=dpi_cliente)

    return render(request,'ver_cuentas.html', {'cliente':cliente})

def transferencia(request,dpi_cliente):
    
    cliente = Cliente.objects.prefetch_related('cuentas').get(dpi=dpi_cliente)
    cuentas = Cuenta.objects.exclude(cliente=dpi_cliente).select_related('cliente')

    return render(request,'transferencias.html', {'cliente':cliente,'cuentas':cuentas})

def realizar_transferencia(request):

    cuenta_origen = Cuenta.objects.get(numero_cuenta=request.POST['cuenta_origen'])
    cuenta_destino = Cuenta.objects.get(numero_cuenta=request.POST['cuenta_destino'])

    if cuenta_origen.saldo < Decimal(request.POST['monto']):

        messages.error(request,'El saldo de la cuenta es insuficiente')

        return redirect('transferencia',cuenta_origen.cliente.dpi)
    
    else:
        transaccion_retiro = Transaccion.objects.create(
            cuenta = cuenta_origen,
            monto = request.POST['monto'],
            tipo = 'Retiro',
            descripcion = 'Transferencia a otra cuenta'
        )

        cuenta_origen.saldo = cuenta_origen.saldo - Decimal(request.POST['monto'])
        cuenta_origen.save()

        transaccion_deposito = Transaccion.objects.create(
            cuenta = cuenta_destino,
            monto = request.POST['monto'],
            tipo = 'Deposito',
            descripcion = 'Transferencia desde otra cuenta'
        )

        cuenta_destino.saldo = cuenta_destino.saldo + Decimal(request.POST['monto'])
        cuenta_destino.save()
    
        messages.success(request,'Transferencia Exitosa')
        return redirect('transferencia',cuenta_origen.cliente.dpi)
    
def historial(request,numero_cuenta):

    cliente_id = Cuenta.objects.get(numero_cuenta=numero_cuenta).cliente.dpi
    transacciones = Transaccion.objects.filter(cuenta=numero_cuenta)

    return render(request,'historial.html',{'transacciones':transacciones,'cliente_id':cliente_id,'numero_cuenta':numero_cuenta})

def filtrar(request):
    cliente_id = Cuenta.objects.get(numero_cuenta=request.GET['cuenta']).cliente.dpi
    transacciones = Transaccion.objects.filter(cuenta=request.GET['cuenta'],fecha=request.GET['fecha'])
    return render(request,'historial.html',{'transacciones':transacciones,'cliente_id':cliente_id,'numero_cuenta':request.GET['cuenta']})
