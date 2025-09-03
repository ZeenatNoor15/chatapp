from django.shortcuts import render
from rest_framework.views import APIView
from rest_framework.response import Response
from django.contrib.auth.models import User
from django.contrib.auth import authenticate , login , logout
from rest_framework.permissions import IsAuthenticated
from .models import Room, Message, CustomUser
from .serializers import RoomSerializers, MessageSerializer

# json format dictionary hti hai jis mai hum key and value lty hai or is api mai bi "json format" use ho ra hai.
class SignupAPI(APIView):
    def post(self , request):
        username=request.data.get('username')
        email=request.data.get('email')
        password=request.data.get('password')
        
        if not username or not password:
            return Response({"ERROR": "YOU NOT ADD USERNAME AND PASSWORD"} , status=400)
        
        if User.objects.filter(username=username).exists():
            return Response({"MESSAGE": "ALREADY USERNAME EXISTS"} , status=400)
        
        if User.objects.filter(email=email).exists():
            return Response({"MESSAGE": "ALREADY EMAIL EXISTS"} , status=400)

        user=User.objects.create_user(username=username, password=password, email=email)
        return Response({"MESSAGE": "sUCCESSFULLY USER CREATED"}, status=201)

class LoginAPI(APIView):
    def post(self, request):
            username_or_email=request.data.get('username')
            password=request.data.get('password')
            
            if not  username_or_email or not password:
                  return Response({"ERROR": "YOU NOT ADD USERNAME AND PASSWORD"} , status=400)
              
            if '@' in username_or_email:
                user_obj=User.objects.get(email= username_or_email)
                username=user_obj.username
            else:
                username=username_or_email    
            
            user=authenticate(username=username , password=password)
            if user is not None: 
                login(request ,user)
                return Response({"MESSAGE": "sUCCESSFULLY USER LOGIN"}, status=200)
            return Response({"ERROR": "iNVALID CREDENTIAL"} , status=400)

class LogoutAPI(APIView):
    #  ye check krta hai jo user login ho ga sirf woe hit kry ga  
    permission_classes=[IsAuthenticated]   
    #  ye Apis class base hain inka reference self hta hai 
    def post(self,request):
        # session id htany k lye krai gy 
        logout(request)
        return Response("Successfully logout",status=200)       
    
class CheckLogin(APIView):
    def get (self, request):
      if request.user.Is_authenticated:
          return Response({"Logged_In":True})
      return Response({"Logged_In":False})
  
class GetAllUser(APIView):
    permission_classes = [IsAuthenticated]  
    def get(self, request):
        user=User.objects.exclude(id=request.user.id).exclude(is_superuser=True)
        data =[{"id":u.id , "username":u.username} for u in user ] 
        return Response(data)
        
class CreatePrivateRoom(APIView):
    permission_classes=[IsAuthenticated]
    # http link k lye ye "request" use hti hai
    # self class jo bnai hai usky lye use hta hai jo bi objects add ho gy unka refernce k tor pr use hta hai.
    def post(self, request):
        other_user_id=request.data.get('user_id')
        if not other_user_id:
            return Response({"ERROR":"THE USER ID IS NOT FOUND"} ,status=400)
        # sorted hmesha result list mai dyta hai 
        users_id=sorted([request.user.id, other_user_id])
        room_name=f"{users_id[0]}_{users_id[1]}"
        
        room, created =Room.objects.get_or_create(
            name=room_name,
            defaults={'created_by': request.user}
        )
        return Response({"room":{"id" : room.id , "room_name":room.name}}, status=201)

class PostMessage(APIView):
    permission_classes= [IsAuthenticated]
    def post(self, request):
        room_id=request.data.get('room_id')
        text=request.data.get('text')
        
        if not room_id or not text:
            return Response({"ERROR": "The room or text is not available"} , status=400)
        
        room=Room.objects.get(id=room_id)
        # data ak object hai or wo create kr ra hai is room column mai. 
        data=Message.objects.create(room=room, sender=request.user, text=text)
        # jb data bhjna hai to serilizer ki zarort ni lkin jb table sy nikalna hai to serializer bnana must hai 
        serializer=MessageSerializer(data)
        return Response(serializer.data)
    
class GetMessage(APIView):
    permission_classes=[IsAuthenticated]
    
    def get(self, request, roomid):   
        if not roomid:
         return Response({"Error":"ID is not given"}, status=400)
        message=Message.objects.filter(room=roomid).order_by('timestamp')
        serializer=MessageSerializer(message, many=True)
        return Response(serializer.data)
    

class NewSignupAPI(APIView):
    def post(self , request):
        username=request.data.get('username')
        phone_number=request.data.get('phone_number')
        password=request.data.get('password')
        
        if not username or not phone_number or not password:
            return Response({"ERROR": "USERNAME AND PASSWORD AND PHONE NUMBER ARE REQUIRED"} , status=400)
        
        if User.objects.filter(username=username).exists():
            return Response({"MESSAGE": "ALREADY USERNAME EXISTS"} , status=400)
        
        if CustomUser.objects.filter(phone_number=phone_number).exists():
            return Response({"MESSAGE": "ALREADY PHONE NUMBER EXISTS"} , status=400)

        user = User.objects.create_user(username=username, password=password)
        CustomUser.objects.create(user=user, phone_number=phone_number)
        return Response({"MESSAGE": "SUCCESSFULLY USER CREATED"}, status=201)

    # def post(self , request):
    #     username=request.data.get('username')
    #     phone_number=request.data.get('phone_number')
    #     password=request.data.get('password')
        
    #     if not username or not phone_number or not password:
    #         return Response({"ERROR": "USERNAME AND PASSWORD AND PHONE NUMBER ARE REQUIRED"} , status=400)
        
    #     if User.objects.filter(username=username).exists():
    #         return Response({"MESSAGE": "ALREADY USERNAME EXISTS"} , status=400)
        
    #     if User.objects.filter(phone_number=phone_number).exists():
    #         return Response({"MESSAGE": "ALREADY PHONE NUMBER EXISTS"} , status=400)

    #     user= User.objects.create(username=username, password=password)
    #     CustomUser.objects.create(user=user, phone_number=phone_number)
    #     return Response({"MESSAGE": "sUCCESSFULLY USER CREATED"}, status=201)      
    
class NewLoginAPI(APIView):
    def post(self, request):
            phone_number=request.data.get('phone_number')
            password=request.data.get('password')
            
            if not phone_number or not password:
                  return Response({"ERROR": "YOU NOT ADD PHONE NUMBER AND PASSWORD"} , status=400)
              
            if phone_number:  
                user_obj=CustomUser.objects.get(phone_number=phone_number)
                users = user_obj.user
                username = users.username
            
            user=authenticate(username=username , password=password)
            if user is not None: 
                login(request ,user)
                return Response({"MESSAGE": "sUCCESSFULLY USER LOGIN"}, status=200)
            return Response({"ERROR": "iNVALID CREDENTIAL"} , status=400) 
            
class NewGetAllUser(APIView):
    permission_classes = [IsAuthenticated]  
    def get(self, request):
        users = CustomUser.objects.exclude(id=request.user.id).exclude(user__is_superuser=True)
        data = [{"id": u.id, "phone_number": u.phone_number} for u in users]
        return Response(data)

# class NewCreatePrivateRoom(APIView):
#     permission_classes=[IsAuthenticated]
#     def get(self, request):
#         other_id=request.data.get('user_id')
#         if not other_id:
#             return Response({"Error": "User not found"}, status=400)
#         users_id=sorted([request.user.id , other_id])
#         room_name=f"{users_id[0]}_{users _id[1]}"
#         room, created=Room.objects.get_or_create(
#             name=room_name,
#             defaults={'created_by': request.user}
#         )
#         return Response({"room":{"id" : room.id, "room_name":room.name}}, status=201)

class NewCreatePrivateRoom(APIView):
    permission_classes=[IsAuthenticated]
    def post(self, request):
        other_user_id=request.data.get('user_id')
        if not other_user_id:
            return Response({"ERROR":"THE USER ID IS NOT FOUND"} ,status=400)
        users_id=sorted([request.user.id, other_user_id])
        room_name=f"{users_id[0]}_{users_id[1]}"
        
        room, created =Room.objects.get_or_create(
            name=room_name,
            defaults={'created_by': request.user}
        )
        return Response({"room":{"id" : room.id , "room_name":room.name}}, status=201)

    