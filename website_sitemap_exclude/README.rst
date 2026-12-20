=======================
Website Sitemap Exclude
=======================

Excluye de ``/sitemap.xml`` las rutas que se configuren, con un valor distinto por sitio
web. Opcionalmente, excluye también lo que el ``robots.txt`` del sitio bloquea.

Configuración
=============

1. Ir a **Sitio web > Configuración > Ajustes** y elegir el sitio web.
2. En la sección **Rastreo y SEO**, completar **Rutas excluidas del sitemap** con una ruta
   o prefijo por línea, por ejemplo::

       /shop
       /forum

3. Opcional: marcar **Excluir también lo bloqueado en robots.txt**.
4. Guardar.

Uso
===

* Se omite toda URL cuya ruta sea igual a una línea, o que empiece con ella seguida de
  ``/`` o ``?``. ``/forum`` excluye ``/forum`` y ``/forum/hilo-1``, pero no
  ``/forumulario``.
* Las líneas vacías y las que empiezan con ``#`` se ignoran. A una línea sin ``/``
  inicial se le agrega, y se le quita la ``/`` final.
* Con la casilla marcada, se lee el ``robots.txt`` que el sitio sirve en ese dominio,
  con las reglas del grupo ``User-agent: *``. Se aplica la regla de Google: gana la
  regla más larga, y ante un empate gana ``Allow``. ``*`` y ``$`` funcionan como
  comodines. Los grupos de otros bots (``User-agent: Googlebot``) no cuentan.
* Si el campo está vacío y la casilla desmarcada, el sitemap no cambia.
* Al guardar cualquiera de los dos ajustes, o el ``robots.txt``, se borra la caché del
  sitemap de ese sitio (los adjuntos ``/sitemap-<id>-*.xml``). Sin esto, Odoo la
  regenera recién a las 12 horas.
* Las exclusiones aplican solo a ``/sitemap.xml``: el autocompletado de enlaces del
  editor sigue ofreciendo esas páginas.

Detalle técnico
===============

El controlador de ``/sitemap.xml`` marca el contexto del sitio web y
``website._enumerate_pages`` filtra lo que devuelve cuando ve esa marca. No se
reescribe el controlador.

Si el sitio tiene dominio y se pide el sitemap desde otro, Odoo sirve un ``robots.txt``
con ``Disallow: /``. Con la casilla marcada, ese sitemap queda vacío y responde 404,
igual que el ``robots.txt`` le indica a los bots.

Créditos
========

Autores
-------

* Blanco Martín y Asociados SpA
