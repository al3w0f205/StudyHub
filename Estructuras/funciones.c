#include <stdio.h>
#include <string.h>
#include "funciones.h"

int menu(){

    printf("Seleccione una opcion: \n");
    printf("1.- Crear Contacto\n");
    printf("2.- Mostrar Contactos\n");
    printf("3.- ActualizarContacto\n");
    printf("4.- Eliminar Contacto\n");
    printf("5.- Salir\n");
    printf(">> ");
    int opc = ValidarEnteroConRango(1,5);
    return opc;



}

void CrearContacto(Persona *personas, int *n){
    printf("Ingrese el nombre de la persona: ");
    leerCadena(personas[*n].nombre, 20);
    printf("Ingrese la edad de la persona %d: ", *n);
    personas[*n].edad = ValidarEnteroConRango(1,80);
    printf("Ingrese el telefono de la persona %d: ", *n);
    personas[*n].telefono = ValidarEnteroConRango(10000, 99999);
    printf("Ïngrese el numero de direcciones de la persona %d: ", *n);
    personas[*n].numDireccion = ValidarEnteroConRango(1,3);
    personas[*n].estado = 1;
    for (int i = 0; i < personas[*n].numDireccion; i++)
    {
        printf("Direccion %d: ", i);
        leerCadena(personas[*n].direcciones[i].calle, 20);
        printf("Calle%d: ", i);
        personas[*n].direcciones[i].numero = ValidarEnteroConRango(1, 9999);
    }(*n)++; 
    printf("Contacto creado con exito\n");



}

void MostrarContactos(){
    printf("Mostrar Contactos\n");
}
int ValidarEnteroConRango(int a, int b){
    int n = 0, aux =0;
    do
    {
        aux = scanf("%d", &n);
        while((getchar()) != '\n');
        if (aux != 1 || n < a || n > b)
        {
            printf("Error: el valor ingreasdo es invalido\n");
            printf("Por favor intente de nuevo");
            printf(">> ");
        }
    } while (aux != 1 || n < a || n > b);
    
    return n;
}
