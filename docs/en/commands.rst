Command reference
=================

The command reference, in alphabetical order. The names and argument order
follow the engine's C++ functions and the Doxygen comments in the headers. The
Python package exposes them as module functions and Session methods, for example
``import surfit; surfit.area(...)``; the Python-only helpers -- ``Session``,
``values``, ``grid_auto``, ``add_surface``, ``progress``, ``viewer`` -- are
described in :doc:`python`.

Each entry lists the arguments in call order, the description, the parameters and
an example when the header has one. Arguments in brackets are optional. The
names in the list follow the headers and may be descriptive; pass the values
positionally to the module function or the Session method, and check
:doc:`python` for the Python keyword names.

The descriptions are the original English header comments; the Russian page
keeps the same entries.

A
-

``area``
    **Call order:** ``value area_name inside``

    Using this rule the resulting surface approximates area with constant
    "value" in least squares meaning. Value can be set to any real number or
    "undef".

    * **value** — real number for surface approximation in area (default:
      ``"undef"``)
    * **area_name** — name of area dataset (default: ``"*"``)
    * **inside** — if inside is equal to 1, then surface will be
      approximated inside area, else outside (default: ``1``)

``area_add``
    **Call order:** ``value weight area_name inside``

    This function modifies previous (modifiable) rule by adding the area
    rule with some weight. Use this rule if you don't know "value" exactly.
    Using this rule the resulting surface approximates area with "value"
    taking into account a previous (modifiable) rule.

    * **value** — real number for surface approximation in area
    * **weight** — informational weight for this rule
    * **area_name** — name of area dataset (default: ``"*"``)
    * **inside** — if inside is equal to 1, then surface will be
      approximated inside area, else outside (default: ``1``)

``area_completer``
    **Call order:** ``area_name D1 D2 alpha w inside``

    * **area_name** — area name (default: ``"*"``)
    * **D1** — weight coefficient for rule that the resulting surface should
      tend to constant surface (default: ``1``)
    * **D2** — weight coefficient for rule that the resulting surface should
      tend to plane surface (default: ``2``)
    * **alpha** — anisotropy angle (degrees) (default: ``0``)
    * **w** — anisotropy factor (default: ``1``)
    * **inside** — if inside is equal to 1, then area_completer will work
      inside area, else outside (default: ``1``)

``area_completer_add``
    **Call order:** ``weight area_name D1 D2 alpha w inside``

    * **weight** — weight coefficient. This gridding rule will be added with
      this weight coefficient to previous gridding rule. (default: ``1``)
    * **area_name** — area name (default: ``"*"``)
    * **D1** — weight coefficient for rule that the resulting surface should
      tend to constant surface (default: ``1``)
    * **D2** — weight coefficient for rule that the resulting surface should
      tend to plane surface (default: ``2``)
    * **alpha** — anisotropy angle (degrees) (default: ``0``)
    * **w** — anisotropy factor (default: ``1``)
    * **inside** — if inside is equal to 1, then area_completer will work
      inside area, else outside (default: ``1``)

``area_del``
    **Call order:** ``area_name``

    removes area from at 'area_name' position

``area_geq``
    **Call order:** ``value area_name penalty_factor inside``

    This rule adds the surface condition - "the resulting surface in area
    should be greater than or equal to value".

    * **value** — resulting surface values should be greater than or equal
      to this real number
    * **area_name** — name of area dataset (default: ``"*"``)
    * **penalty_factor** — parameter for penalty (default: ``0``)
    * **inside** — if inside is equal to 1, then surface values should be
      greater than or equal to value inside area, else outside (default:
      ``1``)

``area_getId``
    **Call order:** ``area_name``

    returns unique area identificator

``area_getName``
    **Call order:** ``area_name``

    returns name of area

``area_getNameAt``
    **Call order:** ``position``

    returns name of area at position "pos"

``area_hist``
    **Call order:** ``area_name histogram_name penalty_factor inside``

    * **area_name** — name of the area for histogram fitting (default:
      ``"*"``)
    * **histogram_name** — name of the desired histogram (default: ``"*"``)
    * **penalty_factor** — parameter for penalty (default: ``-1``)
    * **inside** — if inside is equal to 1, then area_hist will work inside
      area, else outside (default: ``1``)

``area_invert``
    **Call order:** ``area_name``

    changes area interior inside or outside area

``area_leq``
    **Call order:** ``value area_name penalty_factor inside``

    This rule adds the surface condition - "the resulting surface in area
    should be lower than or equal to value".

    * **value** — resulting surface values should be lower than or equal to
      this real number
    * **area_name** — name of area dataset (default: ``"*"``)
    * **penalty_factor** — parameter for penalty (default: ``0``)
    * **inside** — if inside is equal to 1, then surface values should be
      lower than or equal to value inside area, else outside (default:
      ``1``)

``area_load``
    **Call order:** ``filename "area_name"``

    loads area from surfit datafile. if no areaname specified, then loads
    the first area in the file.

    * **filename** — surfit datafile file filename
    * **area_name** — area name for load (default: ``NULL``)

    Example::

        area_load "C:\\area.dat" my_area

``area_load_bln``
    **Call order:** ``filename "area_name"``

    loads area from Surfer BLN files and sets its name to "areaname". Loads
    all areas from file if no areaname specified.

    Example::

        area_load_bln "C:\\area.bln" area_from_bln

``area_load_shp``
    **Call order:** ``filename "area_name"``

    loads area named "area_name" from ERSI shape file. Loads all areas if no
    area_name specified.

    * **filename** — ERSI shape file name
    * **area_name** — area name for load (default: ``NULL``)

    Example::

        area_load_shp "C:\\area.shp" my_area

``area_mean``
    **Call order:** ``mean_value area_name penalty_factor inside``

    This rule adds the surface condition - "the resulting surface mean value
    in area should be equal to real number".

``area_read``
    **Call order:** ``filename "area_name" first_column_position second_column_position "delimiters" skip_lines grow_by``

    reads area from formatted text file and sets its name to "areaname"

    * **filename** — file name of formatted text file
    * **areaname** — name for area dataset (default: ``NULL``)
    * **col1** — column with X coordinates (default: ``1``)
    * **col2** — column with Y coordinates (default: ``2``)
    * **skip_lines** — number of lines to skip header (default: ``0``)
    * **delimiters** — delimiters between columns. May be " ", "\t", "," or
      other symbols (default: ``" \t"``)
    * **grow_by** — 250

    Example::

        area_read "C:\\area.txt" my_area
        area_read "C:\\area2.txt" my_area2 2 3 "\t"

``area_save``
    **Call order:** ``"filename" area_name``

    saves area to surfit datafile

    Example::

        area_save "C:\\area.dat" my_area

``area_save_bln``
    **Call order:** ``"filename" area_name``

    saves area to Surfer BLN file

    * **filename** — name for BLN file
    * **area_name** — area name. If area_name = "\*" then saves all areas
      (default: ``"*"``)

    Example::

        area_save_bln "C:\\area.bln" my_area

``area_save_shp``
    **Call order:** ``"filename" area_name``

    saves area to ERSI shape file

    * **filename** — ERSI shape file name
    * **area_name** — area name (default: ``"*"``)

    Example::

        area_save_shp "C:\\area.shp" my_area

``area_setName``
    **Call order:** ``new_name area_name``

    sets name of area

``area_size``
    **Call order:** *none*

    returns number of areas in memory

``area_surf``
    **Call order:** ``surf_name mult inside``

    Using this rule the resulting surface approximates area in least squares
    meaning with values taken from the other surface.

    * **surf_name** — name of surface. Resulting surface will approximate
      this surface values inside (or outside) area. (default: ``"*"``)
    * **area_name** — name of area dataset (default: ``"*"``)
    * **inside** — if inside is equal to 1, then surface will be
      approximated inside area, else outside (default: ``1``)

``area_surf_add``
    **Call order:** ``surf_name weight area_name inside``

    This function modifies previous (modifiable) rule by adding the
    area_surf rule with some weight. Using this rule the resulting surface
    approximates area with other surface "values" taking into account a
    previous (modifiable) rule.

    * **surf_name** — name of surface. Resulting surface will approximate
      this surface values inside (or outside) area. (default: ``"*"``)
    * **weight** — informational weight for this rule (default: ``1``)
    * **area_name** — name of area dataset (default: ``"*"``)
    * **inside** — if inside is equal to 1, then surface will be
      approximated inside area, else outside (default: ``1``)

``area_surf_geq``
    **Call order:** ``surf_name area_name penalty_factor inside``

    This rule adds the surface condition - "the resulting surface in area
    should be greater than or equal to other surface".

``area_surf_leq``
    **Call order:** ``surf_name area_name penalty_factor inside``

    This rule adds the surface condition - "the resulting surface in area
    should be lower than or equal to other surface".

``area_wmean``
    **Call order:** ``weighted_mean_value area_name surf_name penalty_factor inside``

    This rule adds the surface condition - "the resulting surface weighted
    mean value in area should be equal to real number".

``area_write``
    **Call order:** ``"filename" area_name "delimiter"``

    writes area to formatted text file

    * **area_name** — name of the area object (default: ``"*"``)
    * **filename** — text file filename
    * **delimiter** — delimiter between columns. May be " ", "\t", "," or
      other symbols (default: ``"\t"``)

    Example::

        area_write "C:\\area.txt" my_area

``areas_info``
    **Call order:** *none*

    prints information about all areas

C
-

``clear_data``
    **Call order:** *none*

    removes all data from memory

``clear_rules``
    **Call order:** *none*

    Drops the gridding rules but keeps the loaded data.

``cntr_del``
    **Call order:** ``cntr_name``

    removes contour from memory

``cntr_div_real``
    **Call order:** ``value cntr_name``

    divides contour values with real value

``cntr_getId``
    **Call order:** ``contour_name``

    returns unique contour identificator

``cntr_getName``
    **Call order:** ``cntr_position``

    returns name of contour

``cntr_getNameAt``
    **Call order:** ``position``

    returns name of cntr at position "pos"

``cntr_load``
    **Call order:** ``filename "cntrname"``

    reads countour named 'cntrname' from surfit datafile

``cntr_load_bln``
    **Call order:** ``filename "cntrname"``

    loads contour named "cntrname" from BLN file. Loads all contours if no
    "cntrname" specified.

``cntr_load_shp``
    **Call order:** ``filename "cntrname" "zfield"``

    reads countour named 'cntrname' from ERSI shape file. Loads all contours
    if no "cntrname" specified. If zfield is specified, then reads contours
    with constant value from attribute named "zfield"

``cntr_minus_real``
    **Call order:** ``value cntr_name``

    deducts real value from contour values

``cntr_mult_real``
    **Call order:** ``value cntr_name``

    multiplies contour values with real value

``cntr_plus_real``
    **Call order:** ``value "cntr_name"``

    adds real value to contour values

``cntr_read``
    **Call order:** ``filename "cntrname" columns col1 col2 col3 "delimiters" skip_lines``

    reads cntr from formatted text file

    * **filename** — name of formatted text file
    * **cntrname** — name for contour object
    * **col1** — column with X coordinates (default: ``1``)
    * **col2** — column with Y coordinates (default: ``2``)
    * **col3** — colimn with Z values (default: ``3``)
    * **delimiters** — delimiter between columns. May be " ", "\t", "," or
      other symbols (default: ``" \t"``)
    * **skip_lines** — number of lines to skip header (default: ``0``)
    * **grow_by** — 250

``cntr_save``
    **Call order:** ``filename cntr_name``

    saves contour to surfit datafile

``cntr_save_bln``
    **Call order:** ``"filename" cntr_name``

    saves cntre to BLN file

    * **filename** — name for BLN file
    * **cntr_name** — contour name (default: ``"*"``)

    Example::

        cntr_save_bln "C:\\cntr.bln" my_cntr

``cntr_save_shp``
    **Call order:** ``"filename" cntr_name``

    saves contour to ESRI shape file

``cntr_setName``
    **Call order:** ``"new_name" cntr_name``

    sets name of contour

``cntr_size``
    **Call order:** *none*

    returns number of contours in memory

``cntr_smooth``
    **Call order:** ``cntr_name cnt``

    Adds points into contour line to make contour smoother.

``cntr_to_curv``
    **Call order:** ``cntr_name``

    makes curve from contour

``cntr_to_pnts``
    **Call order:** ``cntr_name step``

    makes points from contour

``cntr_write``
    **Call order:** ``filename cntr_name "delimiter"``

    saves contour to formatted text file.

``cntrs_info``
    **Call order:** *none*

    prints information about all contours in memory

``completer``
    **Call order:** ``D1 D2``

    This rule describes the resulting surface behavior in the areas of low
    data density. This rule applies to whole resulting surface. Here is
    simple example of "completer" D1 and D2 variables influence: \image html
    surface_and_points.jpg "completer 0 1" \image html
    surface_and_points2.jpg "completer 1 5" \image html
    surface_and_points3.jpg "completer 1 0"

    * **D1** — weight coefficient for rule that the resulting surface should
      tend to constant surface (default: ``1``)
    * **D2** — weight coefficient for rule that the resulting surface should
      tend to plane surface (default: ``2``)
    * **alpha** — anisotropy angle (degrees) (default: ``0``)
    * **w** — anisotropy factor (default: ``1``)

``completer_add``
    **Call order:** ``weight D1 D2``

    This function modifies previous (modifiable) rule by adding the
    completer rule with some weight. This rule applies to whole resulting
    surface.

    * **weight** — informational weight for this rule (default: ``1``)
    * **D1** — weight coefficient for rule that the resulting surface should
      tend to constant surface (default: ``1``)
    * **D2** — weight coefficient for rule that the resulting surface should
      tend to plane surface (default: ``2``)
    * **alpha** — anisotropy angle (degrees) (default: ``0``)
    * **w** — anisotropy factor (default: ``1``)

``contour``
    **Call order:** ``cntr_name``

    Using this rule the resulting surface approximates contour values.

    * **cntr_name** — contour name (default: ``"*"``)

``contour_add``
    **Call order:** ``weight cntr_name``

    This rule modifies a previous (modifiable) rule by adding the contour
    rule with some weight. Use this rule if you don't know contour values
    exactly. Using this rule the resulting surface approximates contour
    taking into account a previous (modifiable) rule.

    * **weight** — informational weight for this rule
    * **cntr_name** — contour name (default: ``"*"``)

``contour_geq``
    **Call order:** ``cntr_name penalty_factor``

    This rule adds the surface condition - "the resulting surface at contour
    should be greater than or equal to contour values".

    * **cntr_name** — contour name (default: ``"*"``)
    * **penalty_factor** — parameter for penalty (default: ``0``)

``contour_leq``
    **Call order:** ``cntr_name penalty_factor``

    This rule adds the surface condition - "the resulting surface at contour
    should be lower than or equal to the contour values".

    * **cntr_name** — contour name (default: ``"*"``)
    * **penalty_factor** — parameter for penalty (default: ``0``)

``curv_del``
    **Call order:** ``"curv_name"``

    removes curve at 'curv_name' position from memory

``curv_getId``
    **Call order:** ``curve_name``

    returns unique curve identificator

``curv_getName``
    **Call order:** ``position_number``

    returns name of curve

``curv_getNameAt``
    **Call order:** ``position``

    returns name of curv at position "pos"

``curv_load``
    **Call order:** ``filename "curvname"``

    loads curve from surfit datafile

``curv_load_bln``
    **Call order:** ``filename "curv_name"``

    loads curve named "curvname" from BLN file. Loads all curves if no
    curvname specified.

``curv_load_shp``
    **Call order:** ``filename "curv_name"``

    loads curve named "curvname" from ERSI shape file. Loads all curves if
    no name specified

``curv_read``
    **Call order:** ``filename "curvname" 1st_column 2nd_column "delimiters" number_of_lines_to_skip``

    loads curve from formatted text file

    * **filename** — name of formatted text file
    * **curvname** — name for curv dataset (default: ``NULL``)
    * **col1** — column with X coordinates (default: ``1``)
    * **col2** — column with Y coordinates (default: ``2``)
    * **skip_lines** — number of lines to skip header (default: ``0``)
    * **delimiter** — delimiters between columns. May be " ", "\t", "," or
      other symbols (default: ``" \t"``)
    * **grow_by** — 250

    Example::

        curv_read "C:\\curv.txt" my_curv
        curv_read "C:\\curv2.txt" my_curv2 2 3 "\t"

``curv_save``
    **Call order:** ``"filename" curv_name``

    saves curve to surfit datafile

``curv_save_bln``
    **Call order:** ``"filename" curv_name``

    saves curve to BLN file

    * **filename** — name for BLN file
    * **curv_name** — curv name (default: ``"*"``)

    Example::

        curv_save_bln "C:\\curv.bln" my_curv

``curv_save_shp``
    **Call order:** ``"filename" curv_name``

    saves curve to ERSI shape file

``curv_setName``
    **Call order:** ``"new_name" curv_name``

    sets name of curve

``curv_size``
    **Call order:** *none*

    returns number of curvs in memory

``curv_to_cntr``
    **Call order:** ``value curv_name``

    makes contour with given constant Z-value from curve

``curv_write``
    **Call order:** ``"filename" curv_name "delimiter"``

    saves curve to formatted text file.

``curve``
    **Call order:** ``value curve_name``

    Using this rule the resulting surface approximates the curve with
    constant real number.

    * **value** — real number for surface approximation at curve
    * **curv_name** — curve name (default: ``"*"``)

``curve_add``
    **Call order:** ``value weight curv_name``

    This rule modifies a previous (modifiable) rule by adding the curve rule
    with some weight. Use this rule if you don't know "value" exactly. Using
    this rule the resulting surface approximates the curve with "value",
    taking into account a previous (modifiable) rule.

    * **value** — real number for surface approximation at curve
    * **weight** — informational weight for curve gridding rule
    * **curv_name** — curve name (default: ``"*"``)

``curve_geq``
    **Call order:** ``value curv_name penalty_factor``

    This rule adds the surface condition - "the resulting surface at curve
    should be greater than or equal to value".

    * **value** — surface should be greater than or equal to this real
      number
    * **curv_name** — curve name (default: ``"*"``)
    * **penalty_factor** — parameter for penalty (default: ``0``)

``curve_leq``
    **Call order:** ``value curv_name penalty_factor``

    This rule adds the surface condition - "the resulting surface at curve
    should be lower than or equal to value".

    * **value** — surface should be lower than or equal to this real number
    * **curv_name** — curve name (default: ``"*"``)
    * **penalty_factor** — parameter for penalty (default: ``0``)

``curve_surf``
    **Call order:** ``surf_name curv_name``

    Using this rule the resulting surface approximates curve with other
    surface values.

    * **surf_name** — name of surface. The resulting surface will
      approximate this surface at curve. (default: ``"*"``)
    * **curv_name** — curve name (default: ``"*"``)

``curve_surf_add``
    **Call order:** ``surf_name weight curv_name``

    This function modifies previous (modifiable) rule by adding the
    curve_surf rule with some weight. Using this rule, the resulting surface
    approximates curve with other surface "values" taking into account a
    previous (modifiable) rule.

    * **surf_name** — name of surface. The resulting surface will
      approximate this surface at curve. (default: ``"*"``)
    * **weight** — informational weight for this rule (default: ``1``)
    * **curv_name** — curve name (default: ``"*"``)

``curve_surf_geq``
    **Call order:** ``surf_name curv_name penalty_factor``

    This rule adds the surface condition - "the resulting surface at curve
    should be greater than or equal to other surface values".

    * **surf_name** — name of surface. The resulting surface should be
      greater than or equal to this surface values at curve. (default:
      ``"*"``)
    * **curv_name** — curve name (default: ``"*"``)
    * **penalty_factor** — parameter for penalty (default: ``0``)

``curve_surf_leq``
    **Call order:** ``surf_name curv_name penalty_factor``

    This rule adds the surface condition - "the resulting surface at curve
    should be lower than or equal to other surface values".

    * **surf_name** — name of surface. The resulting surface should be lower
      than or equal to this surface values at curve. (default: ``"*"``)
    * **curv_name** — curve name (default: ``"*"``)
    * **penalty_factor** — parameter for penalty (default: ``0``)

``curvs_info``
    **Call order:** *none*

    prints information about all curves in memory

D
-

``datafile_append``
    **Call order:** *none*

``datafile_mode``
    **Call order:** *none*

``datafile_new``
    **Call order:** *none*

``dem``
    **Call order:** ``dem_name``

    Using this rule the resulting surface approximates DEM in least squares
    meaning.

    * **dem_name** — name of DEM dataset (default: ``"*"``)

``dem_D1``
    **Call order:** ``dem_name``

    calculates value of :math:`\int\limits_\Omega \left[ f_x^2 + f_y^2
    \right] dx dy` for DEM

``dem_D2``
    **Call order:** ``dem_name``

    calculates value of :math:`\int\limits_\Omega \left[ f_{xx}^2 +
    2f_{xy}^2 + f_{yy}^2 \right] dx dy` for DEM

``dem_add``
    **Call order:** ``weight dem_name``

    This function modifies previous (modifiable) rule by adding the dem rule
    with some weight.

    * **weight** — informational weight for this rule
    * **dem_name** — name of DEM dataset (default: ``"*"``)

``dem_auto_decomp``
    **Call order:** ``eps dem_name``

    calls dem_decomp until difference between original DEM norm and
    decomposed DEM norm will be lower than eps

``dem_decomp``
    **Call order:** ``dem_name``

    makes one wavelet-decomposition for dem

``dem_del``
    **Call order:** ``dem_name``

    removes DEM from memory

``dem_div``
    **Call order:** ``dem1_name dem2_name``

    Performs operation with DEMs cells values: dem1 = dem1 / dem2

``dem_div_real``
    **Call order:** ``val dem_name``

    Performs operation with DEMs cells values: dem = dem / val

``dem_full_recons``
    **Call order:** ``dem_name``

    makes all possible wavelet-reconstruction (recontructs original dem)

``dem_getCountX``
    **Call order:** ``dem_name``

    returns the number of X-nodes for DEM

``dem_getCountY``
    **Call order:** ``dem_name``

    returns the number of Y-nodes for DEM

``dem_getId``
    **Call order:** ``dem_name``

    returns unique dem identificator

``dem_getName``
    **Call order:** ``dem_name``

    returns name of dem

``dem_getNameAt``
    **Call order:** ``position``

    returns name of dem at position "pos"

``dem_getStepX``
    **Call order:** ``dem_name``

    returns step between X-nodes for DEM

``dem_getStepY``
    **Call order:** ``dem_name``

    returns step between Y-nodes for DEM

``dem_getValue``
    **Call order:** ``x y dem_name``

    calculates DEM value at (x,y) point

``dem_get_details_level``
    **Call order:** ``dem_name``

    returns the depth of wavelet decomposition for dem

``dem_gradient``
    **Call order:** ``"newname" dem_name``

    calculates "DEM of gradients lengths" from DEM

``dem_load``
    **Call order:** ``filename "demname"``

    loads DEM named 'demname' from surfit datafile. If no demname specified,
    then loads the first one.

    * **filename** — surfit datafile
    * **demname** — name of DEM (optional) (default: ``0``)

``dem_load_dtm``
    **Call order:** ``hdr_filename "demname" "bin_filename"``

    loads DEM from DTM files (hdr + bin)

``dem_load_globe``
    **Call order:** ``filename``

    loads DEM from GTOPO30 files (The Global Land One-km Base Elevation
    (GLOBE) Project)

``dem_load_grd``
    **Call order:** ``filename "demname"``

    loads DEM from SURFER grd file (ASCII format)

    * **filename** — Surfer GRD-ASCII file
    * **demname** — name of DEM (optional) (default: ``0``)

``dem_load_hgt``
    **Call order:** ``hgt_filename "demname"``

    loads DEM from HGT files (Shuttle Radar Topographic Mission files)

``dem_load_hgt_zip``
    **Call order:** ``hgt_filename "demname"``

    loads DEM from zipped HGT files (Shuttle Radar Topographic Mission
    files)

``dem_maxz``
    **Call order:** ``dem_name``

    calculates maximum Z-value for DEM

``dem_minus``
    **Call order:** ``dem1_name dem2_name``

    Performs operation with DEMs cells values: dem1 = dem1 - dem2

``dem_minus_real``
    **Call order:** ``val dem_name``

    Performs operation with DEMs cells values: dem = dem - val

``dem_minz``
    **Call order:** ``dem_name``

    calculates minimum Z-value for DEM

``dem_mult``
    **Call order:** ``dem1_name dem2_name``

    Performs operation with DEMs cells values: dem1 = dem1 * dem2

``dem_mult_real``
    **Call order:** ``val dem_name``

    Performs operation with DEMs cells values: dem = dem * val

``dem_plus``
    **Call order:** ``dem1_name dem2_name``

    Performs operation with DEMs cells values: dem1 = dem1 + dem2

``dem_plus_real``
    **Call order:** ``val dem_name``

    Performs operation with DEMs cells values: dem = dem + val

``dem_project``
    **Call order:** ``"newname" dem_name``

    recalculates d_dem "DEM" on grid using bilinear interpolation algorithm

``dem_recons``
    **Call order:** ``dem_name``

    makes one wavelet-reconstruction for dem

``dem_resid``
    **Call order:** ``"filename" dem_name points_name``

    calculates residuals between points and DEM Saves result to text file.

``dem_save``
    **Call order:** ``"filename" dem_name``

    saves DEM to surfit datafile

``dem_save_dtm``
    **Call order:** ``"filename" dem_name``

    saves DEM to DTM files (hdr + bin). The header is written to "filename";
    the binary is written next to it under the name the reader derives, the
    header's last three characters replaced by "bin" (usa.hdr gives
    usa.bin). Rows go from the north edge, as the reader expects.

``dem_save_grd``
    **Call order:** ``"filename" dem_name``

    saves DEM to SURFER grd file (ASCII format)

``dem_save_xyz``
    **Call order:** ``"filename" dem_name``

    saves DEM to XYZ text format

``dem_set``
    **Call order:** ``dem1_name dem2_name``

    Performs operation with DEMs cells values: dem1 = dem2

``dem_setName``
    **Call order:** ``"new_name" dem_name``

    sets name of DEM

``dem_set_real``
    **Call order:** ``val dem_name``

    Performs operation with DEMs cells values: dem = val

``dem_size``
    **Call order:** *none*

    \returns number of DEMs in memory

``dem_to_mask``
    **Call order:** ``true_from true_to dem_name``

    makes mask by DEM. Value will be true, if it lies in interval
    [true_from, true_to]

``dem_to_pnts``
    **Call order:** ``dem_name "new_name"``

    transforms DEM to points

``dem_to_surf``
    **Call order:** ``dem_name``

    makes surface from DEM

``dem_undef``
    **Call order:** ``new_undef_value dem_name``

    sets new undefined value for DEM

``dems_info``
    **Call order:** *none*

    prints information about DEMs in memory

F
-

``fault``
    **Call order:** ``curv_name``

    This rule modifies special gridding rules by adding "fault" condition.
    This modification leads to special behavior of the resulting surface:
    the parts of resulting surface between fault curve are independent of
    each other. This rule is very useful in pressure field reconstruction,
    or structural surfaces modeling.

    * **curv_name** — curve name (default: ``"*"``)

``file_info``
    **Call order:** ``"filename"``

    prints info about surfit datafile contents

``file_load``
    **Call order:** ``"filename"``

    automatically recognizes file format and loads data

``file_save``
    **Call order:** ``"filename"``

    saves all data to surfit datafile

``flow_area``
    **Call order:** ``value area_name``

``flow_contour``
    **Call order:** ``contour_name``

``flow_curve``
    **Call order:** ``value curve_name``

``flow_points``
    **Call order:** ``value "points_name"``

G
-

``geq``
    **Call order:** ``value penalty_factor``

    This rule adds the surface condition - "the resulting surface should be
    greater than or equal to value".

    * **value** — resulting surface values should be lower than or equal to
      this real number
    * **penalty_factor** — parameter for penalty (default: ``0``)

``get_current_solver_long_name``
    **Call order:** *none*

    Long name of the solver chosen by ``set_solver``.

``get_current_solver_short_name``
    **Call order:** *none*

    Short name of the solver chosen by ``set_solver``.

``get_solver_long_name``
    **Call order:** ``pos``

    Long name of the solver at the given position.

``get_solver_short_name``
    **Call order:** ``pos``

    Short name of the solver at the given position.

``get_solvers_count``
    **Call order:** *none*

    Number of available solvers.

``get_threads``
    **Call order:** *none*

    returns max number of threads to execute

``grid``
    **Call order:** ``stepX stepY percent``

    constructs grid with cells size stepX and stepY. Resulting grid will
    cover all loaded datasets with overcome border.

    * **stepX** — cell length in X direction (default: ``0``)
    * **stepY** — cell length in Y direction (default: ``0``)
    * **percent** — border length in percent (default: ``2``)
    * **gridname** — name of grid (default: ``NULL``)

``grid2``
    **Call order:** ``stepX stepY percent``

    constructs grid with cells size stepX and stepY. Resultin grid will
    cover all loaded datasets with overcome border. Number of nodes in each
    direction is a number equal to :math:`2^n`, where n is an integer
    number.

    * **stepX** — cell length in X direction (default: ``0``)
    * **stepY** — cell length in Y direction (default: ``0``)
    * **percent** — border length in percent (default: ``2``)
    * **gridname** — name of grid (default: ``NULL``)

``grid_check``
    **Call order:** *none*

    checks for grid existance

``grid_get``
    **Call order:** ``startX endX stepX startY endY stepY "gridname"``

    constructs grid

    * **startX** — X-coordinate of the first node of the grid
    * **endX** — X-coordinate of the last node of the grid
    * **stepX** — distance between two neighbour X-nodes
    * **startY** — Y-coordinate of the first node of the grid
    * **endY** — Y-coordinate of the last node of the grid
    * **stepY** — distance between two neighbour Y-nodes
    * **gridname** — name for grid (optional) (default: ``NULL``)

``grid_get2``
    **Call order:** ``startX endX stepX startY endY stepY "name"``

    constructs grid. Number of nodes in each direction is a number equal to
    :math:`2^n`, where n is an integer number.

    * **startX** — X-coordinate of the first node of the grid
    * **endX** — X-coordinate of the last node of the grid
    * **stepX** — distance between two neighbour X-nodes
    * **startY** — Y-coordinate of the first node of the grid
    * **endY** — Y-coordinate of the last node of the grid
    * **stepY** — distance between two neighbour Y-nodes
    * **gridname** — name for grid (optional) (default: ``NULL``)

``grid_getCoordNodeX``
    **Call order:** ``i``

    returns X-coordinate of i-th node for grid

``grid_getCoordNodeY``
    **Call order:** ``j``

    returns Y-coordinate of j-th node for grid

``grid_getCountX``
    **Call order:** *none*

    returns the number of X-nodes for grid

``grid_getCountY``
    **Call order:** *none*

    returns the amount of Y-nodes for grid

``grid_getStepX``
    **Call order:** *none*

    returns X-step of grid

``grid_getStepY``
    **Call order:** *none*

    returns Y-step of grid

``grid_get_for_pnts``
    **Call order:** ``Xnodex Ynodes "points_name" "gridname"``

    constructs grid which covers points, and consists of Xnodes*Ynodes
    nodes.

``grid_get_for_pnts_step``
    **Call order:** ``steX stepY "points_name" "gridname"``

    constructs grid with cell size stepX and stepY. Resulting grid will
    cover points dataset.

``grid_get_from_surf``
    **Call order:** *none*

    constructs grid equal to surface grid

``grid_info``
    **Call order:** *none*

    prints grid parametes

``grid_load``
    **Call order:** ``"filename" "gridname"``

    loads grid with name "gridname" from surfit datafile. If no gridname
    specified, then loads first grid from file.

    * **filename** — surfit datafile
    * **gridname** — name of grid (default: ``NULL``)

``grid_save``
    **Call order:** ``"filename"``

    saves grid to surfit datafile.

    * **filename** — surfit datafile

``grid_setCountX``
    **Call order:** ``countX``

    sets the number of X-nodes for grid

``grid_setCountY``
    **Call order:** ``countY``

    sets the amount of Y-nodes for grid

``grid_unload``
    **Call order:** *none*

    unloads grid from memory

H
-

``hist``
    **Call order:** ``"histogram_name" penalty_factor threshold``

    This rule adds the surface condition - "the resulting surface histogram
    should be equal to given histogram".

    * **histogram_name** — desired histogram
    * **penalty_factor** — parameter for penalty (default: ``-1``)
    * **treshold** — another parameter for changing if something going wrong
      :)

``hist_del``
    **Call order:** ``[pos]``

    Removes the histograms matching the name.

``hist_from_pnts``
    **Call order:** ``[pnts_pos] [intervs] [from] [to] [histname]``

    Builds a histogram from the values of a points dataset.

``hist_from_surf``
    **Call order:** ``[surf_pos] [intervs] [from] [to] [histname]``

    Builds a histogram from the values of a surface.

``hist_getName``
    **Call order:** ``[pos]``

    Names of the histograms in memory, or of those matching the pattern.

``hist_getNameAt``
    **Call order:** ``position``

    returns name of hist at position "pos"

``hist_read``
    **Call order:** ``filename minz maxz "histname" col1 "delimiter" skip_lines grow_by``

    reads histogram from formatted text file

    * **filename** — name of formatted text file
    * **histname** — name for histogram object (default: ``NULL``)
    * **minz** — minimum value for X axis
    * **maxz** — maximum value for X axis
    * **col1** — column with histogram values (default: ``1``)
    * **delimiter** — delimiter between columns. May be " ", "\t", "," or
      other symbols (default: ``" \t"``)
    * **skip_lines** — number of lines to skip header (default: ``0``)
    * **grow_by** — 250

``hist_setName``
    **Call order:** ``new_name [pos]``

    Renames a histogram.

``hist_size``
    **Call order:** *none*

    Number of histograms in memory.

``hist_write``
    **Call order:** ``"filename" hist_name value``

    saves histogram to formatted text file. Writes histogram interval bounds
    if three_columns is 1

``hists_info``
    **Call order:** *none*

    Prints a summary of the histograms in memory.

I
-

``init_threads``
    **Call order:** ``cnt``

    sets max number of threads to execute

L
-

``lcm_simple``
    **Call order:** ``permeability viscosity multiplier``

    This gridding rule implements the law of conservation of mass in the
    simplest formulation (with constant formation permeability and constant
    liquid viscosity).

    * **permeability** — constant value for a formation permeability
      (:math:`m^2`). (default: ``1``)
    * **viscosity** — constant value for liquid viscosity (:math:`Pa \cdot
      sec`) (default: ``1``)
    * **scale** — scale factor.

``lcm_simple_add``
    **Call order:** ``weight [permeability] [viscosity] [multiplier]``

    Adds the conservation-of-mass rule with a weight.

``leq``
    **Call order:** ``value penalty_factor``

    This rule adds the surface condition - "the resulting surface should be
    lower than or equal to value".

    * **value** — resulting surface values should be lower than or equal to
      this real number
    * **penalty_factor** — parameter for penalty (default: ``0``)

``log_clear``
    **Call order:** *none*

    Truncates the log file.

``log_open``
    **Call order:** ``[level] [logname]``

    Opens the log file (``surfit.log`` by default) for appending and sets
    the log level.

M
-

``mask``
    **Call order:** ``val "surface_name"``

    Using this rule the resulting surface approximates cells where mask is
    true with constant real number. In case val is equal to word "undef",
    resulting surface would have "undefined values" for cells where mask is
    true.

    * **val** — real number or word "undef" for approximation.
    * **mask_name** — name of mask dataset (default: ``"*"``)

``mask_add``
    **Call order:** ``val weight "surface_name"``

    This function modifies previous (modifiable) rule by adding the mask
    rule with some weight.

    * **val** — real number for approximation.
    * **weight** — informational weight for mask rule
    * **mask_name** — name of mask dataset (default: ``"*"``)

``mask_and``
    **Call order:** ``mask1_name mask2_name``

    makes AND operation: mask1 = mask1 AND mask2

``mask_apply_to_surf``
    **Call order:** ``mask_name surface_name``

    sets undefined values for all surface cells where mask have false
    values.

``mask_completer``
    **Call order:** ``"mask_name" D1 D2 alpha w``

    * **mask_name** — mask name (default: ``"*"``)
    * **D1** — weight coefficient for rule that the resulting surface should
      tend to constant surface (default: ``1``)
    * **D2** — weight coefficient for rule that the resulting surface should
      tend to plane surface (default: ``2``)
    * **alpha** — anisotropy angle (degrees) (default: ``0``)
    * **w** — anisotropy factor (default: ``1``)

``mask_completer_add``
    **Call order:** ``weight "mask_name" D1 D2 alpha w inside``

    * **mask_name** — name of a mask object (default: ``"*"``)
    * **weight** — informational weight for mask gridding rule (default:
      ``1``)
    * **D1** — weight coefficient for rule that the resulting surface should
      tend to constant surface (default: ``1``)
    * **D2** — weight coefficient for rule that the resulting surface should
      tend to plane surface (default: ``2``)
    * **alpha** — anisotropy angle (degrees) (default: ``0``)
    * **w** — anisotropy factor (default: ``1``)

``mask_del``
    **Call order:** ``mask_name``

    removes mask mask from memory

``mask_from_surf``
    **Call order:** ``surface_name``

    makes mask from surface. Resulting mask will have false values for all
    cells, where surface have undefined values.

``mask_geq``
    **Call order:** ``value "mask_name" penalty_factor``

    This rule adds the surface condition - "the resulting surface should be
    greater than or equal to value where mask is true".

    * **value** — resulting surface values should be greater than or equal
      to this real number
    * **mask_name** — name of mask dataset (default: ``"*"``)
    * **penalty_factor** — parameter for penalty (default: ``0``)

``mask_getId``
    **Call order:** ``mask_name``

    returns unique mask identificator

``mask_getName``
    **Call order:** ``mask_name``

    returns name of the mask

``mask_getNameAt``
    **Call order:** ``position``

    returns name of mask at position "pos"

``mask_getValue``
    **Call order:** ``x y mask_name``

    calculates mask value at point (x,y) for the first mask with name
    matching mask_name

``mask_info``
    **Call order:** ``mask_name``

    prints information about mask masks in memory

``mask_leq``
    **Call order:** ``value "mask_name" penalty_factor``

    This rule adds the surface condition - "the resulting surface should be
    lower than or equal to value where mask is true".

    * **value** — resulting surface values should be lower than or equal to
      this real number
    * **mask_name** — name of mask dataset (default: ``"*"``)
    * **penalty_factor** — parameter for penalty (default: ``0``)

``mask_load``
    **Call order:** ``filename mask_name``

    loads mask from surfit datafile. If no mask_name specified, then first
    mask will be loaded.

    * **mask_name** — name of the mask object (default: ``NULL``)
    * **filename** — surfit datafile
    * **mask_name** — name for mask (optional) (default: ``NULL``)

``mask_mean``
    **Call order:** ``mean_value "mask_name" penalty_factor``

    This rule adds the surface condition - "the resulting surface mean value
    should be equal to real number where mask is true".

``mask_not``
    **Call order:** ``mask1_name mask2_name``

    makes NOT operation: mask1 = NOT mask2

``mask_or``
    **Call order:** ``mask1_name mask2_name``

    makes OR operation: mask1 = mask1 OR mask2

``mask_save``
    **Call order:** ``filename mask_name``

    saves first masks with name matching mask_name to surfit datafile

``mask_save_grd``
    **Call order:** ``"filename" mask_name``

    saves masks with name matching mask_name to Surfer grd file (ASCII
    format)

``mask_save_xyz``
    **Call order:** ``"filename" mask_name``

    saves first mask with name matching mask_name to xyz-file (ASCII format)

``mask_setName``
    **Call order:** ``"new_name" mask_name``

    sets name for the mask

``mask_size``
    **Call order:** *none*

    returns number of mask masks in memory

``mask_surf``
    **Call order:** ``"surf_name" mult``

    Using this rule the resulting surface approximates values taken from the
    other surface in least squares meaning where mask is "true".

    * **surf_name** — name of surface (default: ``"*"``)
    * **mask_name** — name of mask dataset (default: ``"*"``)

``mask_surf_add``
    **Call order:** ``"surf_name" weight "mask_name"``

    This function modifies previous (modifiable) rule by adding the
    mask_surf rule with some weight. Using this rule the resulting surface
    approximates other surface "values" where mask is "true", taking into
    account a previous (modifiable) rule.

    * **surf_name** — name of surface (default: ``"*"``)
    * **weight** — informational weight for this rule (default: ``1``)
    * **mask_name** — name of mask dataset (default: ``"*"``)

``mask_surf_geq``
    **Call order:** ``"surf_name" "mask_name" penalty_factor``

    This rule adds the surface condition - "the resulting surface should be
    greater than or equal to other surface values where mask is true".

``mask_surf_leq``
    **Call order:** ``"surf_name" "mask_name" penalty_factor``

    This rule adds the surface condition - "the resulting surface should be
    lower than or equal to other surface values where mask is true".

``mask_to_surf``
    **Call order:** ``mask_name``

    makes surface from mask

``mask_wmean``
    **Call order:** ``weighted_mean_value "mask_name" "surf_name" penalty_factor``

    This rule adds the surface condition - "the resulting surface weighted
    mean value should be equal to real number where mask is true".

``mask_xor``
    **Call order:** ``mask1_name mask2_name``

    makes XOR operation: mask1 = mask1 XOR mask2

``mean``
    **Call order:** ``value penalty_factor``

    This rule adds the surface condition - "the resulting surface mean value
    should be equal to real number".

``mem_info``
    **Call order:** *none*

    prints information about data in memory

P
-

``pnts_abs``
    **Call order:** ``points_name``

    calculates absolute values for points

``pnts_add_noise``
    **Call order:** ``std points_name``

    adds noise distributed as N(0,std) to points

``pnts_concat``
    **Call order:** ``points_name1 points_name2``

    adds scattered data-points from points at pos2 to points at pos1

``pnts_del``
    **Call order:** ``points_name``

    removes points from memory

    * **points_name** — points name (default: ``"*"``)

``pnts_div``
    **Call order:** ``points_name1 points_name2``

    calculates A = A/B, where A - points at pos1, B - points at pos2

``pnts_div_real``
    **Call order:** ``val points_name``

    calculates A = A/B, where A - this class, B - some numeric

``pnts_div_surf``
    **Call order:** ``points_name surf_name``

    calculates A = A/B, where A - points at points_name, B - surface values
    at points

``pnts_filter_by_mask``
    **Call order:** ``points_name mask_name``

    removes all points from points dataset for which mask is undefined

``pnts_filter_by_surf``
    **Call order:** ``eps points_name surf_name``

    removes points from points dataset, if :math:`|z - f(x,y)| >
    \varepsilon`, where (x,y,z) - data points, f(x,y) - surf value at point
    (x,y)

``pnts_filter_in_area``
    **Call order:** ``points_name area_name``

    removes all points from points dataset which are inside of area

``pnts_filter_out_area``
    **Call order:** ``points_name area_name``

    removes all points from points dataset which are outside of area

``pnts_getCount``
    **Call order:** ``"points_name"``

    returns points size (number of points)

``pnts_getId``
    **Call order:** ``points_name``

    returns unique points identificator

``pnts_getName``
    **Call order:** ``points_name``

    returns name of points dataset

``pnts_getNameAt``
    **Call order:** ``position``

    returns name of points at position "pos"

``pnts_info``
    **Call order:** *none*

    prints info about all points datasets

``pnts_inverse_transform``
    **Call order:** ``shiftX scaleX shiftY scaleY points_name``

    makes inverse to pnts_transform operation

``pnts_load``
    **Call order:** ``filename "pntsname"``

    reads points named 'pntsname' from surfit datafile

``pnts_load_shp``
    **Call order:** ``filename "pntsname" "param"``

    reads points from ESRI shape file and names them "pntsname"

``pnts_maxx``
    **Call order:** ``points_name``

    returns maximum X value of all data-points

``pnts_maxy``
    **Call order:** ``points_name``

    returns maximum Y value of all data-points

``pnts_maxz``
    **Call order:** ``points_name``

    returns maximum Z value of all data-points

``pnts_mean``
    **Call order:** ``points_name``

    calculates mean value of all data-points in points

``pnts_minus``
    **Call order:** ``points_name1 points_name2``

    calculates A = A-B, where A - points at pos1, B - points at pos2

``pnts_minus_real``
    **Call order:** ``val points_name``

    calculates A = A-B, where A - this class, B - some numeric

``pnts_minus_surf``
    **Call order:** ``points_name surf_name``

    calculates A = A-B, where A - points at points_name, B - surface values
    at points

``pnts_minx``
    **Call order:** ``points_name``

    returns minimum X value of all data-points

``pnts_miny``
    **Call order:** ``poinst_name``

    returns minimum Y value of all data-points

``pnts_minz``
    **Call order:** ``points_name``

    returns minimum Z value of all data-points

``pnts_mult``
    **Call order:** ``points_name1 points_name2``

    calculates A = A*B, where A - points at pos1, B - points at pos2

``pnts_mult_real``
    **Call order:** ``val points_name``

    calculates A = A*B, where A - this class, B - some numeric

``pnts_mult_surf``
    **Call order:** ``points_name surf_name``

    calculates A = A*B, where A - points at points_name, B - surface values
    at points

``pnts_plus``
    **Call order:** ``points_name1 points_name2``

    calculates A = A+B, where A - points at pos1, B - points at pos2

``pnts_plus_real``
    **Call order:** ``val points_name``

    calculates A = A+B, where A - this class, B - some numeric

``pnts_plus_surf``
    **Call order:** ``points_name surf_name``

    calculates A = A+B, where A - points at points_name, B - surface values
    at points

``pnts_read``
    **Call order:** ``filename "pntsname" col1 col2 col3 col4 "delimiter" skip_lines grow_by``

    reads points from formatted text file

    * **filename** — name of formatted text file
    * **pntsname** — name for points object (default: ``NULL``)
    * **col1** — column with X coordinates (default: ``1``)
    * **col2** — column with Y coordinates (default: ``2``)
    * **col3** — colimn with Z values (default: ``3``)
    * **col4** — column with names. If col4 equal to 0, then no names will
      be read (default: ``0``)
    * **delimiter** — delimiter between columns. May be " ", "\t", "," or
      other symbols (default: ``" \t"``)
    * **skip_lines** — number of lines to skip header (default: ``0``)
    * **grow_by** — 250

``pnts_rotate``
    **Call order:** ``centerX centerY angle points_name``

    rotates points around point with coords (centerX, centerY)

``pnts_save``
    **Call order:** ``"filename" points_name``

    saves points to surfit datafile

    Example::

        pnts_save "C:\\points.dat" "my_points"

``pnts_save_shp``
    **Call order:** ``"filename" points_name``

    saves points to ESRI shapefile format

    Example::

        pnts_save_shp "C:\\points.shp" "my_points"

``pnts_set``
    **Call order:** ``points_name1 points_name2``

    calculates A = B, where A - points at pos1, B - points at pos2

``pnts_setName``
    **Call order:** ``"new_name" points_name``

    sets name of points to new_name

``pnts_set_real``
    **Call order:** ``val points_name``

    calculates A = B, where A - this class, B - some numeric

``pnts_set_surf``
    **Call order:** ``points_name surf_name``

    calculates A = B, where A - points at points_name, B - surface values at
    points

``pnts_size``
    **Call order:** *none*

    returns number of points datasets

``pnts_std``
    **Call order:** ``mean points_name``

    calculates standart deviation value from mean value (for points)

``pnts_to_cntrs``
    **Call order:** ``points_name``

    converts points to contours

``pnts_transform``
    **Call order:** ``shiftX scaleX shiftY scaleY points_name``

    makes geometrical transform on points (shifting and scaling).

``pnts_update_by_surf``
    **Call order:** ``points_name surf_name``

    sets points values to z = f(x,y), where (x,y,z) - data points, f(x,y) -
    surf value at point (x,y)

``pnts_write``
    **Call order:** ``"filename" points_name "delimiter"``

    saves points to formatted text file

``points``
    **Call order:** ``points_name``

    Using this rule the resulting surface approximates points in least
    squares meaning. If each cell contains no more than one point, resulting
    surface interpolates points.

    * **points_name** — name of points dataset (default: ``"*"``)

``points_add``
    **Call order:** ``weight points_name``

    This function modifies previous (modifiable) rule by adding the points
    rule with some weight.

    * **weight** — informational weight for this rule (default: ``1``)
    * **points_name** — name of points dataset (default: ``"*"``)

``points_geq``
    **Call order:** ``points_name penalty_factor``

    This rule adds the surface condition - "the surface should be greater
    than equal to points".

    * **points_name** — name of points dataset (default: ``"*"``)
    * **penalty_factor** — parameter for penalty (default: ``0``)

``points_leq``
    **Call order:** ``points_name penalty_factor``

    This rule adds the surface condition - "the surface should be lower than
    equal to points".

    * **points_name** — name of points dataset (default: ``"*"``)
    * **penalty_factor** — parameter for penalty (default: ``0``)

``putlog``
    **Call order:** ``str``

    Writes a message to the log at the message level.

S
-

``set_solver``
    **Call order:** ``short_name``

    Selects the linear solver by short name: ``cg``, ``jcg``, ``rf``,
    ``jacobi`` or ``ssor``.

``show_c``
    **Call order:** *none*

    Prints the copying conditions.

``show_w``
    **Call order:** *none*

    Prints the warranty disclaimer.

``smooth_contour``
    **Call order:** ``cntr_name penalty_factor``

    This rule tells surfit that resulting surface should approximate contour
    Z-values. The result of approximation is that resulting surface should
    be very similar to given contours. The main difference with contour
    gridding rule is that resulting surface is more smooth near contours.

    * **cntr_name** — contour name (default: ``"*"``)
    * **penalty_factor** — parameter for penalty (default: ``0``)

``smooth_contour_add``
    **Call order:** ``[weight] [cntr_name]``

    Adds the contour-smoothing rule with a weight.

``solvers_info``
    **Call order:** *none*

    Prints the available solvers, long name and short name.

``surf_D1``
    **Call order:** ``surface_name``

    calculates value of :math:`\int\limits_\Omega \left[ f_x^2 + f_y^2
    \right] dx dy` for surface, where f is a surface.

``surf_D2``
    **Call order:** ``surface_name``

    calculates value of :math:`\int\limits_\Omega \left[ f_{xx}^2 +
    2f_{xy}^2 + f_{yy}^2 \right] dx dy` for surface, where f is a surface.

``surf_add_noise``
    **Call order:** ``std surface_name``

    adds normally-distributed noise with parameters N(0,std) to coeff

    * **surface_name** — name of the surface object (default: ``"*"``)
    * **std** — standart deviation

``surf_adj_hist``
    **Call order:** ``[surf_name] [hist_name]``

    Adjusts the surface so that its histogram matches the given one.

``surf_area_maxz``
    **Call order:** ``area_name surface_name``

    returns maximum value for surface in area

``surf_area_mean``
    **Call order:** ``area_name surface_name``

    returns mean value for surface in area

``surf_area_minz``
    **Call order:** ``area_name surface_name``

    returns minimum value for surface in area

``surf_area_wmean``
    **Call order:** ``area_name wsurface_name surface_name``

    returns weighted mean value for surface in area, where wsurface - weight
    function

``surf_auto_decomp``
    **Call order:** ``eps surface_name``

    calls surf_decomp until difference between original surface norm and
    decomposed surface norm will be lower than eps

``surf_cells_in_area``
    **Call order:** ``area_name surface_name``

    returns number of cells in area

``surf_debit``
    **Call order:** ``x y perm visc mult surface_name``

    calculates debit at point (x,y), using four neighbour cells

``surf_debit_rect``
    **Call order:** ``x1 y1 x2 y2 perm visc mult "surface_name"``

    calculates debit in rect

``surf_decomp``
    **Call order:** ``surface_name``

    makes one wavelet-decomposition for surface

``surf_del``
    **Call order:** ``surface_name``

    removes surface from memory

``surf_div``
    **Call order:** ``surface1_name surface2_name``

    Performs operation with surfaces cells values: surface1 = surface1 /
    surface2

``surf_div_area``
    **Call order:** ``surface1_name area_name surface2_name``

    Performs operation with surfaces cells values for cells in area:
    surface1 = surface1 / surface2

``surf_div_value``
    **Call order:** ``val surface_name``

    Performs operation with surfaces cells values: surface = surface / val

``surf_div_value_area``
    **Call order:** ``val area_name surface_name``

    Performs operation with surfaces cells values for cells in area: surface
    = surface / val

``surf_filter_by_mask``
    **Call order:** ``surface_name mask_name``

    makes all cells values undefined for which mask is false

``surf_filter_by_surf``
    **Call order:** ``eps surface1_name surface2_name``

    modifies surface1 cells values. Makes cells values undefined if
    :math:`|f_1(x,y) - f_2(x,y)| > \varepsilon`, where $f_1(x,y)$ - first
    surface, $f_2(x,y)$ - second surface

``surf_filter_in_area``
    **Call order:** ``surface_name area_name``

    makes all cells values undefined which are inside of area

``surf_filter_out_area``
    **Call order:** ``surface_name area_name``

    makes all cells values undefined which are outside of area

``surf_full_recons``
    **Call order:** ``surface_name``

    makes all possible wavelet-reconstructions for surface (recontructs
    original surface)

``surf_getCountX``
    **Call order:** ``surface_name``

    returns the amount of X-nodes for surface

``surf_getCountY``
    **Call order:** ``surface_name``

    returns the amount of Y-nodes for surface

``surf_getId``
    **Call order:** ``surface_name``

    returns unique surface identificator

``surf_getName``
    **Call order:** ``surface_name``

    returns name of surface

``surf_getNameAt``
    **Call order:** ``position``

    returns name of surf at position "pos"

``surf_getStepX``
    **Call order:** ``surface_name``

    returns step between X-nodes for surface

``surf_getStepY``
    **Call order:** ``surface_name``

    returns step between Y-nodes for surface

``surf_getValue``
    **Call order:** ``x y surface_name``

    calculates surface value at point (x,y)

``surf_getValueIJ``
    **Call order:** ``I J surface_name``

    returns surface value at node (I,J)

    * **I** — node number in X direction
    * **J** — node number in Y direction
    * **surface_name** — name of the surface object (default: ``"*"``)

``surf_get_details_level``
    **Call order:** ``surface_name``

    returns the depth of applied wavelet decompositions for surface

``surf_gradient``
    **Call order:** ``surface_name "newname"``

    calculates surface of "gradients lengths" for surface and saves result
    to new surface named "newname"

``surf_info``
    **Call order:** ``surface_name``

    prints some info about surface

``surf_load``
    **Call order:** ``filename surfname``

    loads surface named "surfname" from surfit datafile. If no surfname
    specified, then loads first one.

    * **filename** — surfit datafile
    * **surfname** — name for surface (optional) (default: ``NULL``)

``surf_load_arcgis``
    **Call order:** ``filename "surfname"``

    loads surface from ArcGIS ASCII file

``surf_load_bmp``
    **Call order:** ``filename "surfname"``

    loads surface from Windows bitmap file

``surf_load_gmt``
    **Call order:** ``filename "surfname"``

    loads surface from Generic Mapping Tools grd file (CDF format)

``surf_load_grass``
    **Call order:** ``filename "surfname"``

    loads surface from GRASS ASCII file

``surf_load_grd``
    **Call order:** ``filename "surfname"``

    loads surface from SURFER grd file (ASCII format)

    * **filename** — Surfer grd file (ASCII format)
    * **surfname** — name for the surface (optional) (default: ``0``)

``surf_load_jpg``
    **Call order:** ``filename "surfname"``

    loads surface from JPEG file

``surf_load_xyz``
    **Call order:** ``filename "surfname"``

    loads surface from XYZ 3-column text file

``surf_mask_mean``
    **Call order:** ``mask_name surface_name``

    returns mean value for surface where mask is "true"

``surf_mask_wmean``
    **Call order:** ``mask_name wsurface_name surface_name``

    returns weighted mean value for surface where mask is "true", wsurface -
    weight surface

``surf_maxz``
    **Call order:** ``surface_name``

    returns maximum value for surface

``surf_mean``
    **Call order:** ``surface_name``

    returns mean value for surface

``surf_minus``
    **Call order:** ``surface1_name surface2_name``

    Performs operation with surfaces cells values: surface1 = surface1 -
    surface2

``surf_minus_area``
    **Call order:** ``surface1_name area_name surface2_name``

    Performs operation with surfaces cells values for cells in area:
    surface1 = surface1 - surface2

``surf_minus_value``
    **Call order:** ``val surface_name``

    Performs operation with surfaces cells values: surface = surface - val

``surf_minus_value_area``
    **Call order:** ``val area_name surface_name``

    Performs operation with surfaces cells values for cells in area: surface
    = surface - val

``surf_minz``
    **Call order:** ``surface_name``

    returns minimum value for surface

``surf_mult``
    **Call order:** ``surface1_name surface2_name``

    Performs operation with surfaces cells values: surface1 = surface1 *
    surface2

``surf_mult_area``
    **Call order:** ``surface1_name area_name surface2_name``

    Performs operation with surfaces cells values for cells in area:
    surface1 = surface1 * surface2

``surf_mult_value``
    **Call order:** ``val surface_name``

    Performs operation with surfaces cells values: surface = surface * val

``surf_mult_value_area``
    **Call order:** ``val area_name surface_name``

    Performs operation with surfaces cells values for cells in area: surface
    = surface * val

``surf_plot``
    **Call order:** ``filename surface_name number_of_levels draw_isos draw_colorscale``

    plots surface to PostScript file

``surf_plus``
    **Call order:** ``surface1_name surface2_name``

    Performs operation with surfaces cells values: surface1 = surface1 +
    surface2

``surf_plus_area``
    **Call order:** ``surface1_name area_name surface2_name``

    Performs operation with surfaces cells values for cells in area:
    surface1 = surface1 + surface2

``surf_plus_value``
    **Call order:** ``val surface_name``

    Performs operation with surfaces cells values: surface = surface + val

``surf_plus_value_area``
    **Call order:** ``val area_name surface_name``

    Performs operation with surfaces cells values for cells in area: surface
    = surface + val

``surf_project``
    **Call order:** ``surface_name "newname"``

    recalculates surface on current grid using bilinear interpolation
    algorithm

``surf_recons``
    **Call order:** ``surface_name``

    makes one wavelet-reconstruction for surface

``surf_resid``
    **Call order:** ``filename surface_name points_name``

    calculates residuals between points values and surface values,
    calculated at points (x,y) coordinates. Saves result to text file.

``surf_save``
    **Call order:** ``filename surface_name``

    saves surface to surfit datafile

``surf_save_arcgis``
    **Call order:** ``"filename" surface_name``

    saves surface to ArcGIS ASCII file

``surf_save_bmp``
    **Call order:** ``"filename" surface_name``

    saves surface to Windows BitMap file in grayscale colours

    * **filename** — bitmap file
    * **surface_name** — name of surface dataset (default: ``"*"``)

``surf_save_gmt``
    **Call order:** ``"filename" surface_name``

    saves surface to Generic Mapping Tools grd file (CDF format)

``surf_save_grass``
    **Call order:** ``"filename" surface_name``

    saves surface to GRASS ASCII file

``surf_save_grd``
    **Call order:** ``"filename" surface_name format``

    saves surface to SURFER grd file

    * **filename** — SURFER grd file
    * **surface_name** — name of surface dataset (default: ``"*"``)
    * **format** — 0 - ascii, 1 - binary, 2 - Surfer7 binary (default:
      ``0``)

``surf_save_jpg``
    **Call order:** ``"filename" surface_name``

    saves surface to JPEG in grayscale colours

    * **filename** — jpeg file
    * **surface_name** — name of surface dataset (default: ``"*"``)
    * **quality** — jpeg quality 0..255 (default: ``255``)

``surf_save_xyz``
    **Call order:** ``"filename" surface_name``

    saves surface to XYZ text format

    * **filename** — XYZ text file
    * **surface_name** — name of surface dataset (default: ``"*"``)

``surf_set``
    **Call order:** ``surface1_name surface2_name``

    Performs operation with surfaces cells values: surface1 = surface2

``surf_setName``
    **Call order:** ``"new_name" surface_name``

    sets name for surface

``surf_set_area``
    **Call order:** ``surface1_name area_name surface2_name``

    Performs operation with surfaces cells values for cells in area:
    surface1 = surface2

``surf_set_value``
    **Call order:** ``val surface_name``

    Performs operation with surfaces cells values: surface = val

``surf_set_value_area``
    **Call order:** ``val area_name surface_name``

    Performs operation with surfaces cells values for cells in area: surface
    = val

``surf_size``
    **Call order:** *none*

    returns amount of surfaces in surfaces

``surf_std``
    **Call order:** ``mean surface_name``

    calculates standard deviation for surface cells values with respect to
    surface mean value

``surf_sum``
    **Call order:** ``surface_name``

    returns sum of all surface cell values

``surf_sum_area``
    **Call order:** ``area_name surface_name``

    returns sum of all surface cells values in area

``surf_swapxy``
    **Call order:** ``surface_name``

    swaps X and Y coordinates

``surf_to_dem``
    **Call order:** ``"surface_name"``

    transforms surface to DEM.

``surf_to_mask``
    **Call order:** ``true_from true_to surface_name``

    makes mask by surface. Cells values will be converted to "true" values
    if their values are in interval [true_from, true_to], else to "false"
    values.

``surf_to_pnts``
    **Call order:** ``surface_name``

    transforms surface to points

``surf_trace_cntr``
    **Call order:** ``surface_name step from to``

    Converts surface to contours using isoline tracing algorithm.

    * **surface_name** — name of surfaces for converting (default: ``"*"``)
    * **from** — starting value for isolines. If not set then determines
      automatically. (default: ``FLT_MAX``)
    * **step** — step between isolines values. If not set then determines
      automatically. (default: ``FLT_MAX``)
    * **to** — ending value for isolines. If not set then determines
      automatically. (default: ``FLT_MAX``)

``surf_undef``
    **Call order:** ``new_undef_value surface_name``

    sets undefined value for surface

``surf_wmean``
    **Call order:** ``wsurface_name surface_name``

    returns weighted mean value for surface

``surface``
    **Call order:** ``"surface_name"``

    Using this rule the resulting surface approximates other surface in
    least squares meaning.

    * **surface_name** — name of surface dataset (default: ``"*"``)

``surface_add``
    **Call order:** ``weight "surface_name"``

    This function modifies previous (modifiable) rule by adding the surface
    rule with some weight.

    * **weight** — informational weight for this rule
    * **surface_name** — name of surface dataset (default: ``"*"``)

``surface_geq``
    **Call order:** ``"surface_name" penalty_factor``

    This rule adds the surface condition - "the surface should be greater
    than equal to other surface".

    * **surface_name** — name of surface dataset (default: ``"*"``)
    * **penalty_factor** — parameter for penalty (default: ``0``)

``surface_leq``
    **Call order:** ``"surface_name" penalty_factor``

    This rule adds the surface condition - "the surface should be lower than
    equal to other surface".

    * **surface_name** — name of surface dataset (default: ``"*"``)
    * **penalty_factor** — parameter for penalty (default: ``0``)

``surfit``
    **Call order:** *none*

    Runs the gridding algorithm on the current task; if no rules were added,
    default rules are created from the loaded data.

``surfs_info``
    **Call order:** *none*

    prints information about surfaces in surfaces

T
-

``trend``
    **Call order:** ``D1 D2 "surface_name"``

    This rule determines resulting surface behaviour in regions out low
    information density. This rule tells, that in these regions resulting
    surface should be similar to other surface (which is called trend).

    * **D1** — informational weight for rule that sounds "resulting surface
      should have the same gradients as trend surface" (default: ``1``)
    * **D2** — informational weight for rule that sounds "resulting surface
      should have the same curvature as trend surface" (default: ``2``)
    * **surface_name** — name of surface dataset. This is a trend surface.
      (default: ``"*"``)

``trend_add``
    **Call order:** ``weight D1 D2 "surface_name"``

    This function modifies previous (modifiable) rule by adding the trend
    rule with some weight.

    * **weight** — informational weight for trend rule
    * **D1** — informational weight for rule that sounds "resulting surface
      should have the same gradients as trend surface" (default: ``1``)
    * **D2** — informational weight for rule that sounds "resulting surface
      should have the same curvature as trend surface" (default: ``0``)
    * **surface_name** — name of surface dataset. This is a trend surface.
      (default: ``"*"``)

``triangulate``
    **Call order:** *none*

    Builds a surface by triangulating the loaded points.

``types_info``
    **Call order:** *none*

    Returns the list of data types the front end knows.

V
-

``value``
    **Call order:** ``val``

    * **val** — real number for surface approximation. Also you may set val
      to "undef" string to fill surface with undef_value values.

``value_add``
    **Call order:** ``weight val``

    This function modifies previous (modifiable) rule by adding the value
    rule with some weight. This rule applies to whole resulting surface.

    * **weight** — informational weight for this rule (default: ``1``)
    * **val** — real number for surface approximation (default: ``0``)

W
-

``wmean``
    **Call order:** ``value "surface_name" penalty_factor``

    This rule adds the surface condition - "the resulting surface weighted
    mean value should be equal to real number".
