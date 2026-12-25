The contact management application is written is python using flask package and html for static webpage,
it uses mysql database to save user's name, email and messages, it also feature searching for users if 
already exist to avoid duplicate of data on the database.

Docker command to build and run the application
-> docker build -t app:v1 .

#this run the application image in deteach mode and bind the listen port to 5001
-> docker run -d --name contact_web -p 5001:5000 app:v1

For persistence data and backup, i bind my named volume "mysql_data" with mysql data directory, syntax as follows
-> volumes:
        mysql_data:/var/lib/mysql
        
The containers communicate through default network created my compose named "contact_management_default"

How to start using docker compose command 
To start fresh compose ymal file and in deteach mode
-> docker compose up -d 
To remove compose running application with removing/loosing the data saved my the application
-> docker compose down
To remove compose running application with all data saved by the application and named volume
-> docker compose down -v 
6. DOCKERHUB REPOSITORY LINK
-> https://hub.docker.com/repository/docker/abuhaneefah/my_app_image/tags

the .dockerignore, .env file are included for practice and verification