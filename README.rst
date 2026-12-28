*************
Mopidy Mobile
*************

.. image:: https://img.shields.io/pypi/v/Mopidy-Mobile
   :target: https://pypi.org/project/Mopidy-Mobile/
   :alt: Latest PyPI version

.. image:: https://img.shields.io/github/actions/workflow/status/tkem/mopidy-mobile/ci.yml
   :target: https://github.com/tkem/mopidy-mobile/actions/workflows/ci.yml
   :alt: CI build status

.. image:: https://img.shields.io/codecov/c/github/tkem/mopidy-mobile/master.svg
   :target: https://codecov.io/gh/tkem/mopidy-mobile
   :alt: Test coverage

.. image:: https://img.shields.io/github/license/tkem/mopidy-mobile
   :target: https://raw.github.com/tkem/mopidy-mobile/master/LICENSE
   :alt: License

Mopidy Mobile is a simple remote that lets you fully control a Mopidy_
music server from your mobile device.  It is available as a `Web
client extension`_ and an `Android app`_.

    **Important:** Mopidy Mobile is already in extended maintenance
    mode: it is mostly based on deprecated and no longer supported
    technology, and the user interface is showing its age.  Bug reports
    are still welcome, but no new features will be added.  If you are
    new to Mopidy, you may also want to have a look at alternative `Web
    client extensions`_.

In a nutshell, Mopidy Mobile lets you:

- browse and search your entire Mopidy music library
- search within selected directories only
- edit the tracks in the current tracklist
- create and edit playlists
- retrieve cover art from the `Cover Art Archive`_
- choose from multiple available user interface languages


Installation
============

Install the Web client extension from PyPI_::

  pip install Mopidy-Mobile

The Android app is available from the `Google Play`_ store.  You may
also join the `Beta testing program`_ to preview unreleased versions.


Configuration
=============

The following configuration values are available for the Web client
extension:

- ``mobile/enabled``: Whether the extension should be enabled.
  Defaults to ``true``.

- ``mobile/title``: The Web application's title.  The variables
  ``$hostname`` and ``$port`` can be used in the title.  Defaults to
  ``Mopidy Mobile on $hostname``.

- ``mobile/ws_url``: The WebSocket URL used to connect to your Mopidy
  server.  Set this if Mopidy's WebSocket is not available at its
  default path ``/mopidy/ws``, for example when using a reverse
  proxy.  Empty by default.


Project Resources
=================

- `Issue tracker`_
- `Source code`_
- `Change log`_


License
=======

Copyright (c) 2015-2026 Thomas Kemmer.

Licensed under the `Apache License, Version 2.0`_.


Credits
=======

- Original author: `Thomas Kemmer <https://github.com/tkem>`__
- Current maintainer: `Thomas Kemmer <https://github.com/tkem>`__
- `Contributors <https://github.com/tkem/mopidy-mobile/graphs/contributors>`_
- Translations: `slimer <https://github.com/slimer/>`_ (Español,
  Català), `Andrzej Raczkowski <https://github.com/araczkowski/>`_
  (Polski), `Peter Kuderjavy <mailto:kuderjavy@gmail.com>`_
  (Slovenčina), `Gilbert Brault <https://github.com/gbrault>`_
  (Français), `wimpie <https://github.com/70MM13>`_ (Nederlands), `Tom
  Aurlund <mailto:tom.aurlund@gmail.com>`_ (Norsk Bokmål)


.. _Mopidy: https://mopidy.com/
.. _Web client extension: https://mopidy.com/ext/
.. _Web client extensions: https://mopidy.com/ext/
.. _Android app: https://play.google.com/store/apps/details?id=at.co.kemmer.mopidy_mobile
.. _Cover Art Archive: https://coverartarchive.org/

.. _PyPI: https://pypi.org/project/Mopidy-Mobile/
.. _Google Play: https://play.google.com/store/apps/details?id=at.co.kemmer.mopidy_mobile
.. _Beta testing program: https://play.google.com/apps/testing/at.co.kemmer.mopidy_mobile

.. _Source code: https://github.com/tkem/mopidy-mobile
.. _Issue tracker: https://github.com/tkem/mopidy-mobile/issues
.. _Change log: https://github.com/tkem/mopidy-mobile/blob/master/CHANGELOG.rst

.. _Apache License, Version 2.0: https://raw.github.com/tkem/mopidy-mobile/master/LICENSE
