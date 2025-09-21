from abc import ABCMeta, abstractmethod
from typing import List, Optional
import uuid
from airline.services.application_models.passenger import CreatePassengerRequest, CreatePassengerResponse, GetPassengerRequest, GetPassengerResponse, UpdatePassengerRequest, UpdatePassengerResponse
from airline.repositories.passenger_repository import PassengerRepository
from django.contrib.auth.models import User

from airline.models import Passenger
from airline.services.application_models.base import BaseResponse

class PassengerService(metaclass=ABCMeta):
    @abstractmethod
    def create_passenger(self, passenger: CreatePassengerRequest) -> CreatePassengerResponse:
        """Create a new passenger"""
        raise NotImplementedError
    
    @abstractmethod
    def update_passenger(self, passenger_id: uuid.UUID, passenger: UpdatePassengerRequest) -> UpdatePassengerResponse:
        """Update an existing passenger"""
        raise NotImplementedError
    
    @abstractmethod
    def get_passenger(self, passenger: GetPassengerRequest) -> GetPassengerResponse:
        """Get an existing passenger"""
        raise NotImplementedError
    
    @abstractmethod
    def list_passengers(self) -> List[Passenger]:
        """List all passengers"""
        raise NotImplementedError
    @abstractmethod
    def delete_passenger(self, passenger_id: uuid) -> None:
        """Delete an existing passenger"""
        raise NotImplementedError

class DefaultPassengerService(PassengerService):
    repository: PassengerRepository
    
    def __init__(self, repository: PassengerRepository):
        self.repository = repository

    def create_passenger(self, request: CreatePassengerRequest) -> CreatePassengerResponse:
        if not self.__validate_password(request.password, request.confirm_password):
            return CreatePassengerResponse(
                status=False,
                message="Unable to create passenger, password does not match",
                username=None,
                gender=None,
                phone_number=None,
                address=None,
                email=None,
                passenger_nin=None,
                nationality=None
            )

        if self.__check_if_passenger_exist(request):
            return CreatePassengerResponse(
                status=False,
                message="Unable to create passenger, passenger already exists",
                name=None,
                username=None,
                gender=None,
                phone_number=None,
                address=None,
                email=None,
                passenger_nin=None,
                nationality=None
            )

        user = User()
        user.username = request.username
        user.email = request.email
        user.set_password(request.password)
        
        passenger = Passenger()
        passenger.id = uuid.uuid4()
        passenger.name = request.name
        passenger.address = request.address
        passenger.passenger_nin = request.passenger_nin or None
        passenger.gender = request.gender
        passenger.nationality = request.nationality
        passenger.phone_number = request.phone_number
        passenger.user = user
        passenger = self.repository.create_passenger(passenger)
        return CreatePassengerResponse(
            status=True, 
            message="Passenger created successfully",
            name=passenger.name,
            username=passenger.user.username,
            address=passenger.address,
            email=passenger.user.email,
            passenger_nin=passenger.passenger_nin,
            gender=passenger.gender,
            nationality=passenger.nationality,
            phone_number=passenger.phone_number
        )

    def update_passenger(self, passenger_id: uuid.UUID, data: UpdatePassengerRequest) -> UpdatePassengerResponse:
        passenger = self.repository.get_passenger(passenger_id)
        if passenger is None:
            return UpdatePassengerResponse(
                status=False,
                message="Passenger not found.",
                name="",
                username="",
                gender="",
                phone_number="",
                address="",
                email="",
            )

        # Check for username conflict
        if User.objects.filter(username=data.username).exclude(pk=passenger.user.pk).exists():
            return UpdatePassengerResponse(
                status=False,
                message="Username already taken.",
                name=passenger.name,
                username=passenger.user.username,
                gender=passenger.gender,
                phone_number=passenger.phone_number,
                address=passenger.address,
                email=passenger.user.email,
            )

        # Update Passenger and User fields
        passenger.name = data.name
        passenger.gender = data.gender
        passenger.phone_number = data.phone_number
        passenger.address = data.address
        passenger.user.username = data.username
        passenger.user.email = data.email

        # Save changes
        passenger.user.save()       # Save the related User first
        self.repository.save(passenger)  # Then save the Passenger

        return UpdatePassengerResponse(
            status=True,
            message="Passenger updated successfully.",
            name=passenger.name,
            username=passenger.user.username,
            gender=passenger.gender,
            phone_number=passenger.phone_number,
            address=passenger.address,
            email=passenger.user.email,
        )

    # def update_passenger(self, passenger_id: uuid.UUID, request: UpdatePassengerRequest) -> UpdatePassengerResponse:
    #     passenger = self.repository.get_passenger(passenger_id)
    #     if passenger is None:
    #         return UpdatePassengerResponse(
    #             status=False,
    #             message="Passenger not in record",
    #             name="",
    #             username="",
    #             gender="",
    #             phone_number="",
    #             address="",
    #             email=""
    #         )

    #     # Check if username is already taken by another user
    #     if User.objects.filter(username=request.username).exclude(pk=passenger.user.pk).exists():
    #         return UpdatePassengerResponse(
    #             status=False,
    #             message="Username already taken",
    #             name=passenger.name,
    #             username=passenger.user.username,
    #             gender=passenger.gender,
    #             phone_number=passenger.phone_number,
    #             address=passenger.address,
    #             email=passenger.user.email
    #         )

    #     passenger.name = request.name
    #     passenger.user.username = request.username
    #     passenger.user.email = request.email
    #     passenger.gender = request.gender
    #     passenger.phone_number = request.phone_number
    #     passenger.address = request.address

    #     self.repository.save(passenger)

    #     return UpdatePassengerResponse(
    #         status=True,
    #         message="Passenger updated successfully",
    #         name=passenger.name,
    #         username=passenger.user.username,
    #         gender=passenger.gender,
    #         phone_number=passenger.phone_number,
    #         address=passenger.address,
    #         email=passenger.user.email
    #     )


    def get_passenger(self, request: GetPassengerRequest) -> Optional[Passenger]:
        passenger = self.repository.get_by_email(email=request.email)
        if passenger is None:
            return BaseResponse(
                status=False,
                message="Passenger not found"
            )
        return GetPassengerResponse(
            status=True,
            message="Passenger retrieved successfully",
            email=passenger.user.email,
            passenger_nin=passenger.passenger_nin
        )
        
    def list_passengers(self) -> List[Passenger]:
        return self.repository.list_passengers()

    def delete_passenger(self, passenger_id: uuid):
        passenger = self.repository.get(id=passenger_id)
        if passenger:
            try:
                self.repository.delete_passenger(passenger)
                return True
            except Exception as e:
                return f"Error deleting passenger: {str(e)}"
        return "Passenger can not be found"

    def __validate_password(self, password: str, confirm_password: str) -> bool:
        return password == confirm_password

    def __check_if_passenger_exist(self, request: CreatePassengerRequest) -> bool:
    # Check email
        # passenger = self.repository.get_by_email(request.email)
        # #print(f"Email check for {request.email}: {passenger}")
        # if passenger:
        #     return True

        # Check username
        from django.contrib.auth.models import User
        username_exists = User.objects.filter(username=request.username).exists()
        print(f"Username check for {request.username}: {username_exists}")
        if username_exists:
            return True
            
        # # Check NIN
        # nin_exists = Passenger.objects.filter(passenger_nin=request.passenger_nin).exists()
        # print(f"NIN check for {request.passenger_nin}: {nin_exists}")
        # if nin_exists:
        #     return True
            
        return False
    # def __check_if_passenger_exist(self, request: CreatePassengerRequest) -> bool:
    #     passenger = self.repository.get_by_email(request.email)
    #     if passenger:
    #         return True

    #     # Check username directly with Django ORM
    #     if User.objects.filter(username=request.username).exists():
    #         return True
            
    #     # Check NIN directly with Django ORM
    #     if Passenger.objects.filter(passenger_nin=request.passenger_nin).exists():
    #         return True
            
    #     return False