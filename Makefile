all:
	py -3.10 .\src\palladium.py test.pd -o test --code --run

build-comp:
	pyinstaller src/palladium.py --onedir --name pd --add-data "C:\Users\shiva\OneDrive\Desktop\Palladium\Lang\src\packages;packages" --add-data "C:\Users\shiva\OneDrive\Desktop\Palladium\Lang\src\cpackages;cpackages" --icon icon.ico --clean