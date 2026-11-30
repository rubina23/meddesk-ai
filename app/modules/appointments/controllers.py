
from fastapi import APIRouter, Depends, Query, status

from app.modules.appointments.dependencies import get_appointment_service
from app.modules.appointments.schemas import (
    AppointmentCreateRequest,
    AppointmentResponse,
    AppointmentUpdateRequest,
)
from app.modules.appointments.services import AppointmentService
from app.modules.auth.dependencies import get_current_user, require_admin

router = APIRouter(prefix="/appointments", tags=["Appointments"])


@router.get("", response_model=list[AppointmentResponse], status_code=status.HTTP_200_OK)
async def list_appointments(
    patient_name: str | None = Query(default=None),
    status_filter: str | None = Query(default=None, alias="status"),
    service: AppointmentService = Depends(get_appointment_service),
):
    return await service.list_appointments(patient_name=patient_name, status=status_filter)


@router.get("/{appointment_id}", response_model=AppointmentResponse, status_code=status.HTTP_200_OK)
async def get_appointment(
    appointment_id: int,
    service: AppointmentService = Depends(get_appointment_service),
):
    return await service.get_appointment(appointment_id)


@router.post(
    "",
    response_model=AppointmentResponse,
    status_code=status.HTTP_201_CREATED,
    dependencies=[Depends(get_current_user)],
)
async def create_appointment(
    payload: AppointmentCreateRequest,
    service: AppointmentService = Depends(get_appointment_service),
):
    return await service.create_appointment(payload)


@router.patch(
    "/{appointment_id}",
    response_model=AppointmentResponse,
    status_code=status.HTTP_200_OK,
    dependencies=[Depends(get_current_user)],
)
async def update_appointment(
    appointment_id: int,
    payload: AppointmentUpdateRequest,
    service: AppointmentService = Depends(get_appointment_service),
):
    return await service.update_appointment(appointment_id, payload)


@router.delete(
    "/{appointment_id}",
    status_code=status.HTTP_204_NO_CONTENT,
    dependencies=[Depends(require_admin)],
)
async def delete_appointment(
    appointment_id: int,
    service: AppointmentService = Depends(get_appointment_service),
):
    await service.delete_appointment(appointment_id)





# from fastapi import APIRouter, Depends, Query, status

# from app.modules.appointments.dependencies import get_appointment_service
# from app.modules.appointments.schemas import (
#     AppointmentCreateRequest,
#     AppointmentResponse,
#     AppointmentUpdateRequest,
# )
# from app.modules.appointments.services import AppointmentService
# from app.modules.auth.dependencies import require_admin

# router = APIRouter(prefix="/appointments", tags=["Appointments"])


# @router.get("", response_model=list[AppointmentResponse], status_code=status.HTTP_200_OK)
# async def list_appointments(
#     patient_name: str | None = Query(default=None),
#     status_filter: str | None = Query(default=None, alias="status"),
#     service: AppointmentService = Depends(get_appointment_service),
# ):
#     return await service.list_appointments(patient_name=patient_name, status=status_filter)


# @router.get("/{appointment_id}", response_model=AppointmentResponse, status_code=status.HTTP_200_OK)
# async def get_appointment(
#     appointment_id: int,
#     service: AppointmentService = Depends(get_appointment_service),
# ):
#     return await service.get_appointment(appointment_id)


# @router.post(
#     "",
#     response_model=AppointmentResponse,
#     status_code=status.HTTP_201_CREATED,
#     dependencies=[Depends(require_admin)],
# )
# async def create_appointment(
#     payload: AppointmentCreateRequest,
#     service: AppointmentService = Depends(get_appointment_service),
# ):
#     return await service.create_appointment(payload)


# @router.patch(
#     "/{appointment_id}",
#     response_model=AppointmentResponse,
#     status_code=status.HTTP_200_OK,
#     dependencies=[Depends(require_admin)],
# )
# async def update_appointment(
#     appointment_id: int,
#     payload: AppointmentUpdateRequest,
#     service: AppointmentService = Depends(get_appointment_service),
# ):
#     return await service.update_appointment(appointment_id, payload)


# @router.delete(
#     "/{appointment_id}",
#     status_code=status.HTTP_204_NO_CONTENT,
#     dependencies=[Depends(require_admin)],
# )
# async def delete_appointment(
#     appointment_id: int,
#     service: AppointmentService = Depends(get_appointment_service),
# ):
#     await service.delete_appointment(appointment_id)