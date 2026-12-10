module megan_coupling

   implicit none
   private

   public :: megan_coupling_set_nflds

   !> \section arg_table_megan_coupling  Argument Table
   !! \htmlinclude megan_coupling.html
   ! Number of MEGAN VOC emission fields received via Fall_voc, mirrored from
   ! shr_megan_mod during NUOPC advertise before registry allocation (0 if inactive).
   integer, public, protected :: megan_nflds = 0

contains

   subroutine megan_coupling_set_nflds(megan_nflds_in)
      integer, intent(in) :: megan_nflds_in

      megan_nflds = megan_nflds_in
   end subroutine megan_coupling_set_nflds

end module megan_coupling
