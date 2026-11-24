from djoser.serializers import UserCreatePasswordRetypeSerializer, UserSerializer as BaseUserSerializer

from .models import User


class UserCreateSerializer(UserCreatePasswordRetypeSerializer):
    class Meta(UserCreatePasswordRetypeSerializer.Meta):
        model = User
        fields = ('id', 'email', 'full_name', 'phone', 'password')


class UserSerializer(BaseUserSerializer):
    class Meta(BaseUserSerializer.Meta):
        model = User
        fields = ('id', 'email', 'full_name', 'phone')
        read_only_fields = ('email',)
