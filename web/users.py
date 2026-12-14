from werkzeug.security import generate_password_hash

# Kullanıcı adı → şifre hash'i
USERS = {
    "Ateş4732":  generate_password_hash("Ateşistan5315315y741"),
    "Emre6234":  generate_password_hash("ArRu138641756abc"),
    "Samet8949": generate_password_hash("S4mo4327257326759832"),
    "Musap9258": generate_password_hash("Fox@7432683256t"),
    "Fuat1193":  generate_password_hash("Ark3392743267c1y2"),
    "Yasin1561": generate_password_hash("DeAr473289695"),
    "Deniz1425": generate_password_hash("ArBo138641456ste"),
}
