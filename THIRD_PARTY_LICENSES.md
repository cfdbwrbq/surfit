# Third-party licenses

surfit itself is distributed under **GPL-2.0-only** (see `LICENSE`). The
following third-party components are included in the source tree or in the
built binary. Their notices are reproduced or referenced here; the original
files keep their own copyright and license headers.

## CDT — Constrained Delaunay Triangulation

- Files: `src/surfit/src/third_party/cdt/`
- Copyright: Artem Amirkhanov (artem-ogre)
- License: **MPL-2.0**
- Upstream: <https://github.com/artem-ogre/CDT>
- Full license: `src/surfit/src/third_party/cdt/LICENSE`

The CDT files carry MPL-2.0 headers and are not marked “Incompatible With
Secondary Licenses”. They remain MPL-2.0 Covered Software: the source notices
and file-level obligations apply. MPL-2.0 section 3.3 is relevant to combining
them with a larger work, but this inventory does not determine whether a
combined GPL-2.0-only distribution satisfies both licenses. The source is
available in this repository and from the upstream URL above.

### `predicates.h`

- Copyright: 2019, William C. Lenthe
- License: **BSD-3-Clause**
- The full notice is retained at the top of
  `src/surfit/src/third_party/cdt/predicates.h`.

## PTypes

- Files: `src/sstuff/src/ptypes/`
- Copyright: 2001, 2002 Hovik Melikyan
- License: **zlib/libpng**
- License text: `src/sstuff/src/ptypes/LICENSE`

## EasyBMP

- Files: `src/surfit_io/src/EasyBmp/`
- Copyright: 2005–2006 EasyBMP Project / Paul Macklin
- License: **BSD-3-Clause**
- The notice is retained at the top of `EasyBMP.h` and `EasyBMP.cpp`.

## Shapelib

- Files: `src/surfit_io/src/shapelib/`
- Copyright: 1999, 2001 Frank Warmerdam
- License: **MIT-style**, with an LGPL alternative
- The full notice is retained at the top of `shpopen.c`, `dbfopen.c` and
  `shapefil.h`.

## minizip

- Files: `src/globe/src/minizip/`
- Copyright: 1998–2005 Gilles Vollant; portions copyright 1990–2000 Info-ZIP
- License: **zlib-style / Info-ZIP** as stated in `unzip.h` and `unzip.c`
- The notices are retained in those files.

## three.js and OrbitControls

- Files: `workbench/frontend/vendor/`
- Copyright: 2010–2023 Three.js Authors
- License: **MIT**
- Source: `npm package three@0.160.0`; see `workbench/frontend/vendor/README.md`
  and the `@license` header in `three.module.js`.

## Notes

- No Apache-2.0 component is intentionally included. Apache-2.0 is not
  compatible with GPL-2.0-only.
- This file is a compliance inventory, not legal advice. Distributors should
  preserve the referenced notices and make the corresponding source available.
