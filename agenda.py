"""Agenda binaria."""
import os
import struct


class Contacto:
    def __init__(self, id, nombre, telefono, edad, activo=True):
        self.id = id
        self.nombre = nombre
        self.telefono = telefono
        self.edad = edad
        self.activo = activo

    def __str__(self):
        estado = 'Activo' if self.activo else 'Eliminado'
        return f'ID: {self.id} | Nombre: {self.nombre} | Teléfono: {self.telefono} | Edad: {self.edad} | {estado}'


class AgendaContactos:
    def __init__(self, ruta='contactos.dat'):
        self.ruta = ruta
        self.formato = '=i20s15si'  # mismos campos, sin bytes de alineación
        self.tamano_registro = struct.calcsize(self.formato)
        if self.tamano_registro != 43:
            raise RuntimeError('La plataforma no utiliza registros de 43 bytes.')

    @staticmethod
    def _texto_bytes(texto, limite, campo):
        if not isinstance(texto, str) or not texto.strip():
            raise ValueError(f'{campo} no puede estar vacío.')
        if '\x00' in texto:
            raise ValueError(f'{campo} no puede contener bytes nulos.')
        datos = texto.strip().encode('utf-8')
        if len(datos) > limite:
            raise ValueError(f'{campo} admite máximo {limite} bytes UTF-8 (no caracteres).')
        return datos.ljust(limite, b'\x00')

    def _total(self, archivo):
        archivo.seek(0, 2)
        tamano = archivo.tell()
        if tamano % self.tamano_registro:
            raise struct.error('Archivo corrupto: tamaño no múltiplo de 43 bytes.')
        return tamano // self.tamano_registro

    def _leer(self, archivo, id):
        if not isinstance(id, int) or id < 0:
            raise ValueError('El ID debe ser un entero no negativo.')
        total = self._total(archivo)
        if id >= total:
            return None
        archivo.seek(id * self.tamano_registro)
        datos = archivo.read(self.tamano_registro)
        if len(datos) != self.tamano_registro:
            raise struct.error('Registro incompleto.')
        id_guardado, nombre, telefono, edad = struct.unpack(self.formato, datos)
        if id_guardado != id:
            raise struct.error(f'Archivo corrupto: ID inconsistente en posición {id}.')
        try:
            nombre = nombre.rstrip(b'\x00').decode('utf-8')
            telefono = telefono.rstrip(b'\x00').decode('utf-8')
        except UnicodeDecodeError as error:
            raise struct.error('Texto UTF-8 corrupto.') from error
        return Contacto(id_guardado, nombre, telefono, edad, edad != -1)

    def agregar_contacto(self, nombre, telefono, edad):
        nombre_bytes = self._texto_bytes(nombre, 20, 'Nombre')
        telefono_bytes = self._texto_bytes(telefono, 15, 'Teléfono')
        if not isinstance(edad, int) or isinstance(edad, bool) or not 0 <= edad <= 130:
            raise ValueError('La edad debe ser un entero entre 0 y 130.')
        # a+b permite crear el archivo y agregar al final sin sobrescribir.
        with open(self.ruta, 'a+b') as archivo:
            id_nuevo = self._total(archivo)
            if id_nuevo > 2_147_483_647:
                raise ValueError('Se agotó el rango de IDs enteros de 4 bytes.')
            archivo.seek(0, 2)
            archivo.write(struct.pack(self.formato, id_nuevo, nombre_bytes, telefono_bytes, edad))
        return Contacto(id_nuevo, nombre.strip(), telefono.strip(), edad)

    def listar_contactos(self):
        contactos = []
        with open(self.ruta, 'rb') as archivo:
            total = self._total(archivo)
            archivo.seek(0)
            for id in range(total):
                # Lectura secuencial: el cursor avanza un registro cada vez.
                datos = archivo.read(self.tamano_registro)
                id_guardado, nombre, telefono, edad = struct.unpack(self.formato, datos)
                if id_guardado != id:
                    raise struct.error(f'ID inconsistente en registro {id}.')
                if edad == -1:
                    continue
                try:
                    nombre = nombre.rstrip(b'\x00').decode('utf-8')
                    telefono = telefono.rstrip(b'\x00').decode('utf-8')
                except UnicodeDecodeError as error:
                    raise struct.error('Texto UTF-8 corrupto.') from error
                contactos.append(Contacto(id, nombre, telefono, edad))
        return contactos

    def buscar_por_id(self, id):
        with open(self.ruta, 'rb') as archivo:
            contacto = self._leer(archivo, id)  # seek(id * 43)
            return contacto if contacto and contacto.activo else None

    def modificar_telefono(self, id, nuevo_telefono):
        telefono_bytes = self._texto_bytes(nuevo_telefono, 15, 'Teléfono')
        with open(self.ruta, 'r+b') as archivo:
            contacto = self._leer(archivo, id)
            if contacto is None or not contacto.activo:
                return False
            nombre_bytes = self._texto_bytes(contacto.nombre, 20, 'Nombre')
            archivo.seek(id * self.tamano_registro)
            archivo.write(struct.pack(self.formato, id, nombre_bytes, telefono_bytes, contacto.edad))
        return True

    def eliminar_contacto(self, id):
        with open(self.ruta, 'r+b') as archivo:
            contacto = self._leer(archivo, id)
            if contacto is None or not contacto.activo:
                return False
            nombre_bytes = self._texto_bytes(contacto.nombre, 20, 'Nombre')
            telefono_bytes = self._texto_bytes(contacto.telefono, 15, 'Teléfono')
            archivo.seek(id * self.tamano_registro)
            archivo.write(struct.pack(self.formato, id, nombre_bytes, telefono_bytes, -1))
        return True

    def mostrar_estadisticas(self):
        with open(self.ruta, 'rb') as archivo:
            total = self._total(archivo)
            archivo.seek(0)
            activos = 0
            for id in range(total):
                datos = archivo.read(self.tamano_registro)
                id_guardado, _, _, edad = struct.unpack(self.formato, datos)
                if id_guardado != id:
                    raise struct.error(f'ID inconsistente en registro {id}.')
                if edad != -1:
                    activos += 1
        return {'tamano_bytes': os.path.getsize(self.ruta), 'registros': total,
                'activos': activos, 'eliminados': total - activos}


def pedir_entero(mensaje, minimo, maximo):
    while True:
        try:
            valor = int(input(mensaje).strip())
            if minimo <= valor <= maximo:
                return valor
            print(f'Ingrese un número entre {minimo} y {maximo}.')
        except ValueError:
            print('Error: debe ingresar un número entero.')


def main():
    agenda = AgendaContactos()
    while True:
        print('\n' + '=' * 40)
        print(' AGENDA DE CONTACTOS')
        print('=' * 40)
        print('1. Agregar contacto')
        print('2. Listar contactos (secuencial)')
        print('3. Buscar contacto por ID (aleatorio)')
        print('4. Modificar teléfono (aleatorio)')
        print('5. Eliminar contacto')
        print('6. Ver estadísticas del archivo')
        print('7. Salir')
        print('=' * 40)
        opcion = input('Seleccione una opción: ').strip()
        try:
            if opcion == '1':
                nombre = input('Nombre: ')
                telefono = input('Teléfono: ')
                edad = pedir_entero('Edad: ', 0, 130)
                contacto = agenda.agregar_contacto(nombre, telefono, edad)
                print(f'Contacto agregado correctamente. ID asignado: {contacto.id}')
            elif opcion == '2':
                contactos = agenda.listar_contactos()
                if not contactos:
                    print('No hay contactos activos.')
                for contacto in contactos:
                    print(contacto)
            elif opcion == '3':
                id = pedir_entero('ID a buscar: ', 0, 2_147_483_647)
                contacto = agenda.buscar_por_id(id)
                print(contacto if contacto else 'No existe un contacto activo con ese ID.')
            elif opcion == '4':
                id = pedir_entero('ID a modificar: ', 0, 2_147_483_647)
                nuevo = input('Nuevo teléfono: ')
                print('Teléfono actualizado.' if agenda.modificar_telefono(id, nuevo)
                      else 'No existe un contacto activo con ese ID.')
            elif opcion == '5':
                id = pedir_entero('ID a eliminar: ', 0, 2_147_483_647)
                print('Contacto marcado como eliminado.' if agenda.eliminar_contacto(id)
                      else 'No existe un contacto activo con ese ID.')
            elif opcion == '6':
                datos = agenda.mostrar_estadisticas()
                print(f"Tamaño: {datos['tamano_bytes']} bytes | Registros: {datos['registros']} | "
                      f"Activos: {datos['activos']} | Eliminados: {datos['eliminados']}")
            elif opcion == '7':
                print('Hasta luego.')
                break
            else:
                print('Opción inválida. Seleccione del 1 al 7.')
        except FileNotFoundError:
            print('No existe todavía el archivo. Agregue un contacto primero.')
        except (struct.error, ValueError, OSError) as error:
            print(f'Error: {error}')
        except (EOFError, KeyboardInterrupt):
            print('\nOperación cancelada. Hasta luego.')
            break


if __name__ == '__main__':
    main()
