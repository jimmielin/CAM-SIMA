! Number of aerosol modes sizing per-mode registry arrays (CCPP
! number_of_aerosol_modes), populated from mode_defs before registry
! allocation. Leaf module to avoid circular dependencies with physics_types.
module aerosol_mode_dimension

  implicit none
  private

  public :: aerosol_mode_dimension_set

  !> \section arg_table_aerosol_mode_dimension  Argument Table
  !! \htmlinclude aerosol_mode_dimension.html
  integer, public, protected :: nmodes_aero = 4

contains

  subroutine aerosol_mode_dimension_set(nmodes)
    integer, intent(in) :: nmodes

    if (nmodes > 0) nmodes_aero = nmodes

  end subroutine aerosol_mode_dimension_set

end module aerosol_mode_dimension
