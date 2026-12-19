================
Website llms.txt
================

Publica un archivo ``/llms.txt`` en la raíz del sitio web. Ese archivo entrega a los
modelos de lenguaje (LLM) información sobre el sitio: empresa, servicios y enlaces a los
contenidos. El contenido se configura por sitio web.

Está basado en el módulo `website_llms
<https://github.com/OCA/website/tree/16.0/website_llms>`_ de OCA/website, versión 16.0.

Configuración
=============

1. Ir a **Sitio web > Configuración > Ajustes** y elegir el sitio web.
2. En la sección **Rastreo y SEO**, completar **Contenido de llms.txt**.
3. Guardar.

Uso
===

* Con contenido, ``/llms.txt`` responde 200 como ``text/plain; charset=utf-8``.
* Sin contenido, responde 404.
* La URL es una sola para todos los idiomas: no redirige a ``/<idioma>/llms.txt``.
* ``robots.txt`` incluye ``Allow: /llms.txt`` en el grupo ``User-agent: *``. Si en el
  robots.txt personalizado se bloquea a un bot con su propio grupo ``User-agent``, ese
  bloqueo se mantiene.

Ejemplo de contenido::

    # Mi sitio web

    ## Empresa
    - Nosotros: https://midominio.com/aboutus
    - Contacto: https://midominio.com/contactus

Diferencias con la versión 16.0 de OCA
======================================

* Sin contenido responde 404, en vez de generar un texto por defecto.
* La ruta no es multiidioma y está permitida en ``robots.txt``.
* No envía ``Cache-Control: public``: la respuesta puede llevar la cookie de sesión, y un
  proxy compartido no debe guardarla.

Créditos
========

Autores
~~~~~~~

* Escodoo
* Odoo Community Association (OCA)
* Blanco Martín y Asociados SpA

Contribuidores
~~~~~~~~~~~~~~

* `Escodoo <https://www.escodoo.com.br>`_:

  * Marcel Savegnago <marcel.savegnago@escodoo.com.br>

* `Blanco Martín y Asociados SpA <https://www.bmya.cl>`_:

  * Daniel Blanco

Licencia
========

AGPL-3.0 o posterior (https://www.gnu.org/licenses/agpl).
