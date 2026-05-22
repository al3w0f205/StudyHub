struct Direccion
{
    char calle[20];
    int numero;
};

typedef struct
{
    char nombre[20];
    int edad;
    int telefono;
    int numDireccion;
    struct Direccion direcciones[3];
    int estado;
}Persona;

void leerCadena(char *cadena, int n);
