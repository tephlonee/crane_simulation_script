from pymodbus.client import ModbusTcpClient

from pymodbus.exceptions import ModbusException

import time
import csv
import json
import tkinter as tk
from datetime import datetime

client = ModbusTcpClient('127.0.0.1') 

client.connect()

assert client.connected

file_path = "logs.csv"

# Define the headers
headers = ["product_id", "timestamp", "x", "y" , "vaccum"]


class Queue:

    def __init__(self , initial_list = []):
        self.queue = initial_list

    
    def add(self , item):
        self.queue.append(item)

    def get_item(self , add = None):
        if len(self.queue) == 0:
            return add
        
        else:
            if add:
                self.add(add)
                return self.queue.pop(0)

    
    def __len__(self):
        return len(self.queue)




class CSVWriter:
    def __init__(self):
        self.file_path = file_path
        self.headers = headers
        self.file = None
        self.writer = None

    def initialize(self):
       
        self.file = open(self.file_path, mode="w", newline="", encoding="utf-8")
        self.writer = csv.DictWriter(self.file, fieldnames=self.headers)
        self.writer.writeheader()
        self.file.flush()  # ensure header is written

    def write_row(self, row_dict):
        if not self.writer:
            raise RuntimeError("CSVWriter not initialized. Call initialize() first.")
        self.writer.writerow(row_dict)
        self.file.flush()  # flush to disk in case of crash or sudden stop

    def write_rows(self, rows):
        if not self.writer:
            raise RuntimeError("CSVWriter not initialized. Call initialize() first.")
        self.writer.writerows(rows)
        self.file.flush()

    def close(self):
       
        if self.file:
            self.file.close()
            self.file = None
            self.writer = None


class GuiApp():
    
    def __init__(self):
        self.root = tk.Tk()
        self.json_file = open('new.json' , 'w')
        self.json_data = []
        self.run_app()


        self.root.mainloop()

    def run_app(self):

        self.top_level_frame = tk.Frame(self.root)
        self.top_level_frame.pack(padx = 10 , pady=10)

        self.first_row()
        self.app_buttons()
        self.position_displays()
        self.position_display_configuration_buttons()

    
    
    def first_row(self):
        
        tk.Label(self.top_level_frame , text='X').grid(row = 0 , column = 0)

        self.X_label_value_display = tk.Label(self.top_level_frame ,  text='300')
        self.X_label_value_display.grid(row = 0 , column = 1) 


        tk.Label(self.top_level_frame , text='Y').grid(row = 0 , column = 4)

        self.Y_label_value_display = tk.Label(self.top_level_frame , text='150')
        self.Y_label_value_display.grid(row = 0, column = 5)


    def app_buttons(self):
        calibration_value = 5

        
        self.up_button = tk.Button(self.top_level_frame , text='↑' , 
                        command = lambda : 
                         (self.Y_label_value_display.config(text = 
                                    str(int(self.Y_label_value_display.cget('text'))  +
                                     calibration_value)),
                        write_output(2 , int(self.Y_label_value_display.cget('text'))))
        )
        self.up_button.grid(row=3 , column = 3)

        self.left_button = tk.Button(self.top_level_frame , text = '←' , 
                        command = lambda :\
                         (self.X_label_value_display.config(text= 
                            str(int(self.X_label_value_display.cget('text')) - calibration_value)) ,
                             write_output(1 , int(self.X_label_value_display.cget('text'))))
        )
        self.left_button.grid(row = 4, column = 2)

        self.right_button = tk.Button(self.top_level_frame , text = '→' , 
                         command = lambda :\
                         (self.X_label_value_display.config(text= 
                            str(int(self.X_label_value_display.cget('text')) + calibration_value)) , 
                             write_output(1 , int(self.X_label_value_display.cget('text'))))
        )
        self.right_button.grid(row = 4 , column = 4)

        self.down_button = tk.Button(self.top_level_frame , text = '↓' ,
                        command = lambda :\
                         (self.Y_label_value_display.config(text = 
                                    str(int(self.Y_label_value_display.cget('text'))  -
                                     calibration_value)) , 
                         write_output(2 , int(self.Y_label_value_display.cget('text'))))
        )
        self.down_button.grid(row = 5 , column = 3)

    
    def position_display_configuration_buttons(self):
        pass

    
    def one_position_display(self , serial_number):

        tk.Label(self.top_level_frame , text = f'{serial_number + 1}.').grid(row = 9 + serial_number  , column = 0)
        tk.Label(self.top_level_frame , text = 'X=').grid(row = 9 + serial_number , column = 1)

        one_position_x_label_value = tk.Label(self.top_level_frame , text = '')
        one_position_x_label_value.grid(row = 9 + serial_number , column =2)

        tk.Label(self.top_level_frame , text ='Y=').grid(row = 9 + serial_number , column = 4)

        one_position_y_label_value = tk.Label(self.top_level_frame , text = '')
        one_position_y_label_value.grid(row = 9 + serial_number , column=5)

        button_save = tk.Button(self.top_level_frame , text = 'Save' , 
                command = lambda : (self.save_to_json({
                    'setX' : self.X_label_value_display.cget('text'),
                    'setY' : self.Y_label_value_display.cget('text')
                }), 
                    one_position_x_label_value.config(text = self.X_label_value_display.cget('text')),
                    one_position_y_label_value.config(text = self.Y_label_value_display.cget('text'))
                )
        )

        button_save.grid(row = 9 + serial_number , column = 6)


    
    def position_displays(self):

        self.all_displays = []

        for i in range(3):
            self.one_position_display(i)


    def save_to_json(self , data):
        self.json_data.append(data)

        json.dump({
            'actions' : self.json_data  
        } , 
        self.json_file , 
        indent=4
        )

        



csv_writer = CSVWriter()

csv_writer.initialize()

with open('positions.json') as file:
    json_dict = json.load(file)

            
def read_input(address):

    result = client.read_holding_registers(address)

    return result.registers[0]

def write_output(address, value , offset = 5):
    if address == 2:
        pass


    #value = value - offset
    result = client.write_register(address , value)

    print(f"Successfully wrote {value} to address {address}")



def write_coil_input(address , value : bool):

    result = client.write_coil(address , value)

    print(f'Successfully wrote coil {value} to address {address}')

def read_coil(address):
    """Read coil/boolean value"""
    result = client.read_coils(address)

    print('Result from coil' , result)

    if result.isError():
        raise ModbusException(f"Error reading coil {address}")
    return result.bits[0]

def check_sensor(address):
    """Check if sensor detects a package"""
    return read_input(address)

def check_both_sources(sources):
    return check_sensor(17) , check_sensor(18)



actions_address_map = {
    'setX' : 1 , 
    'setY' : 2,
    'vacuum' : 3,
    'run_1' : 4,
    'run_2' : 5,
    'p1running' : 19,
    'p2running' : 20,
    'p1sensor': 21,
    'p2sensor': 22
}

boolean_logics = ['vacuum' , 'p1running' , 'p2running']


def run_process(json_dict , queue , process):
    vaccum_state = 0
    for action in json_dict['actions']:
        for key , value in action.items():
            print('before state' , vaccum_state)
            vaccum_state = value if key == 'vacuum' else vaccum_state
            print('vacuum state' , vaccum_state)
             
            write_output(actions_address_map[key] , value)

            time.sleep(3)

            if vaccum_state == 1:
                csv_writer.write_row({
                    'vaccum' : vaccum_state,
                    'x' : read_input(15),
                    'y' : read_input(16),
                    'timestamp' : datetime.now().strftime("%Y-%m-%dT%H:%M:%S"),
                    'product_id' : process
                })

            if key.startswith('run'):
                while True:
                    print('Waiting while process {process} 2 is runningS')
                    if not read_input(20):
                        break

                    time.sleep(3)

            
            if check_sensor(17):
                queue.add(1)

            if check_sensor(18):
                queue.add(2)


def run_process_2(queue , process):
    instructions ={
        'actions' :
     [
        {
        'vacuum' : 0,
        "setX": 158,
        "setY": 82,
        },
        {
            'vacuum' : 1,
            'setY' : 150 , 
            'setX' : 650
        },
        {
            'setY' : 82, 
            'vacuum' : 0, 
        },
        {
            'setY' : 150,
            'run_2' : 1,
        },

        { 'setY' : 82,
            'vacuum' : 1,
            
        },
        {
            'setY' : 150
        },
        {
            'setX' : 450,
            'setY' : 82
        },
         {
            'setY' : 150,
            'setX' : 945
        },

        {
            'setY' : 82 , 
            'vacuum' : 0,
        },
         {
        "setY": 150,
        "setX": 500
        }

    ]
    }
    
    run_process(instructions, queue , process)

    


def run_process_1(json_dict , queue , process):
    run_process(json_dict , queue , process)
    

def run_the_process(current_process , queue):

    if current_process == 1:
        run_process_1(json_dict , queue , 1)
    
    else:
        run_process_2(queue , 2)


try:
    gui_app = GuiApp()

    while True:
        queue = Queue()

        current_process = queue.get_item()

        if not current_process:
            
            if check_sensor(17):

                run_process_1(json_dict , queue , 1)

            if check_sensor(18):
                run_process_2(queue , 2)

            continue

            
        run_process(current_process , queue)

except (Exception , KeyboardInterrupt):

    gui_app.json_file.close()
    csv_writer.file.close()

    raise KeyboardInterrupt
        

'''

class Simulator:

    def __init__(self):

        self.client = ModbusTcpClient('127.0.0.1') 

        self.client.connect()

    def read_input(self , address):

        result = self.client.read_holding_registers(address)

        return result.registers[0]

    def write_output(self , address, value , offset = 5):
        if address == 2:
            pass


        #value = value - offset
        result = self.client.write_register(address , value)

        print(f"Successfully wrote {value} to address {address}")

        time.sleep(5)


    def write_coil_input(self, address , value : bool):

        result = self.client.write_coil(address , value)

        print(f'Successfully wrote coil {value} to address {address}')

    def read_coil(self , address):
        """Read coil/boolean value"""
        result = self.client.read_coils(address)

        print('Result from coil' , result)

        if result.isError():
            raise ModbusException(f"Error reading coil {address}")
        return result.bits[0]

    def check_sensor(self , address):
        """Check if sensor detects a package"""
        return self.read_input(address)

    def check_both_sources(self , sources):
        return self.check_sensor(17) , self.check_sensor(18)




    def run(self):
        pass



'''


print('Message received' , client)

client.close()