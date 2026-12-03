import json
import random
import string


class Bank:
    database="data.json"
    data=[] # dummy data

    with open("data.json","r") as fs:
        data=json.loads(fs.read())

    @classmethod
    def __update(cls):
        with open(cls.database,"w") as fs:
            fs.write(json.dumps(Bank.data))

    @classmethod
    def __generate_account(cls):
        digit=random.choices(string.digits,k=3)
        alpha=random.choices(string.ascii_letters,k=2)
        special=random.choices("!@#$%^&*",k=1)
        all=digit+alpha+special
            
        random.shuffle(all)
        return "".join(all)
    
    def CreateAccount(self):
        info={
            "name":input("Enter your name: "),
            "age":int(input("Enter the age:")),
            "Phone":(input("Enter the contact no.:")),
            "Email":input("Enter the email:"),
            "pin":int(input("enter Your pin:")),
            "accountNo": Bank.__generate_account() ,
            "Balance":0
        }
        if info["age"]<18 or len(str(info["pin"]))!=4:
            print("Bank account canot be created")
        else:
            print("Bank account Created")
            for i,j in info.items():
                print(f"{i}:{j}")
            Bank.data.append(info)
            Bank.__update()

    def DepositeMoney(self):
        accountno = input("Enter your account number: ")
        pin = int(input("Enter your Pin: "))

        user = [i for i in Bank.data if i["accountNo"] == accountno and i["pin"] == pin]

        if user == False:
            print("User does not exists..")
        
        else:
            amount = int(input("Enter ammount to deposit: "))
            if amount > 10000 or amount < 0:
                print("Sorry the amount is too much to deposit")

            else:
                user[0]["Balance"] += amount
                Bank.__update()
                print("Amount deposited successfully..")


    def WithdrawMoney(self):
        accountno = input("Enter your account number: ")
        pin = int(input("Enter your Pin: "))

        user = [i for i in Bank.data if i["accountNo"]==accountno and i["pin"] == pin]

        if user == False:
            print("User does not exists..")
        
        else:
            amount = int(input("Enter ammount to withdraw: "))
            if user[0]["Balance"] < amount:
                print("Insufficent Balance")

            else:
                user[0]["Balance"] -= amount
                Bank.__update()
                print("Amount withdraw successfully..")

    def showDetails(self):
        accountno = input("Enter your account number: ")
        pin = int(input("Enter your pin: "))

        user = []
        for i in Bank.data:
            if i["accountNo"] == accountno and i["pin"] == pin:
                user.append(i)

        if user == False:
            print("User does not exists..")

        else:
            for key, value in user[0].items():
                print(f"{key} : {value}")


    def deleteAccount(self):
        accountno = input("Enter your account number: ")
        pin = int(input("Enter your pin: "))
        
        user = []
        for i in Bank.data:
            if i["accountNo"] == accountno and i["pin"] == pin:
                user.append(i)
        
        if user == False:
            print("User does not exists..")

        else:
            check = input("Do you really want to delete your account (Y/N): ")
            if check == "N" or check == "n":
                print("Bypassed")    

            else:
                Bank.data.remove(user[0])
                print("User deleted successfully...")
                Bank.__update()


    def updateDetails(self):
        accountno = input("Enter your account number: ")
        pin = int(input("Enter your pin: "))
            
        user = []
        for i in Bank.data:
            if i["accountNo"] == accountno and i["pin"] == pin:
                user.append(i)
            
        if user == False:
            print("User does not exists..")

        else:
            print("You cannot change your account number and balance")

            print("Fill the details for change or leave it empty if no change.")

            new_info = {
                "name" : input("Enter your new name: "),
                "age" : input("Enter your age: "),
                "Email" : input("Enter your updates email: "),
                "pin" : input("Enter your new pin: "),
                "Phone" : input("Enter your phone number: ")

            }

            if new_info["name"] == "":
                new_info["name"] == user[0]["name"]

            if new_info["age"] == "":
                new_info["age"] == user[0]["age"] 

            if new_info["Email"] == "":
                new_info["Email"] == user[0]["Email"]

            if new_info["pin"] == "":
                new_info["pin"] == user[0]["pin"]

            if new_info["Phone"] == "":
                new_info["Phone"] == user[0]["Phone"]               

            new_info["accountNo"] = user[0]["accountNo"]
            new_info["Balance"] = user[0]["Balance"]

            if type(new_info["age"]) == str:
                new_info["age"] = int(new_info["age"])

            if type(new_info["pin"]) == str:
                new_info["pin"] = int(new_info["pin"])

            if type(new_info["Phone"]) == str:
                new_info["Phone"] = int(new_info["Phone"])

            for i in new_info:
                if new_info[i] == user[0][i]:
                    continue
                else:
                    user[0][i] = new_info[i]

            Bank.__update()
            print("details updated successfully...")                     

                                        
user=Bank()


print("Press 1 for Creating new bank account")
print("Press 2 for depositing the amount")
print("Press 3 for withdrawing the money")
print("Press 4 for details")
print("Press 5 for updating the details")
print("Press 6 for deleting your account")

choice=int(input("Enter your Choice: "))

if choice==1:
    user.CreateAccount()
    print(user.data)

if choice == 2:
    user.DepositeMoney()

if choice == 3:
    user.WithdrawMoney()

if choice == 4:
    user.showDetails()    

if choice == 5:
    user.updateDetails()

if choice == 6:
    user.deleteAccount()    

