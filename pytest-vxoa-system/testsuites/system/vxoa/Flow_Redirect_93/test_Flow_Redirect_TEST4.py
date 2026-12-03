import lab_credentials
import pytest
from api.cli.flowscli import FlowsCli
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *
from api.common.cli_dependency import *
from testsuites.system.common.system_helpers import FlowsHelpers
from testsuites.system.common.system_mega_tun_helpers import *
from testsuites.system.common.spirent_helpers import *
from api.common.vrcli import *
from StcPython import StcPython
import os
import sys
import random, time
import json
from datetime import date
from datetime import datetime

pytestmark = [
    pytest.mark.flowRedirect_tcp1W_93_TEST4
]

class TestFlowRedirect_TEST_4(SystemFlowRedirect_93_Temp, TestCase):
    """
    Bug George found.
    Admin down all ports, save, reboot, check all ports are remain admin down.
    author: cchao
    """

    def init(self):
        #self.sp_names = ['NSS2-ecxs1']
        #self.routerId = "<redacted-ip>"
        self.peer_ip = (lab_credentials.get('ip_0792'))
        self.spirent_adv_expected = 20000


    def test_FlowRedirect_5k_tcp(self):
        #self.start_TCL_Traffic()
        version1 = os.environ['Appliance_Version']
        getall_f0 = []
        getall_f1 = []
        getall_f2 = []
        getall_f3 = []
        getall_NA_f0 = []
        getall_NA_f1 = []
        getall_NA_f2 = []
        getall_NA_f3 = []
        
        A_f1_add_f2 = 0
        A_f1_add_f2_lst = []
        A_f3_minus_f0 = 0
        A_f3_minus_f0_lst = []
        NA_f3_minus_f0_lst = []
        NA_f1_add_f2 = 0
        NA_f1_add_f2_lst = []
        
        d1 = date.today()
        self.step.genInfo(d1)

        now = datetime.now()
        self.step.genInfo(now)
        current_time = now.strftime("%H:%M:%S")
        file1 = open("FlowRedirect_traf_%s_version_%s.txt" % (self.traffic_number,version1), "w")
        
        
        for z1 in range(int(self.LoopNumber)):
            self.step.genStep(" LOOP NUMBER STARTS = %s" % z1)

            ##################################################
            ##################################################  
            file1.writelines("\n")
            file1.writelines("%s Traffic %s. Pull number %s TCP Accelerated Filter 0 Flows number\n" % (self.sp_names[0], self.traffic_number, z1))
            file1.writelines("\n")
            self.tcpA_f0 = self.postReatTimeState_Total_TCP_Accelerated_Filter_0_Flow(self.C_NE)
            self.step.genInfo(" SC2 TCP_Accelerated_Filter_0_Flow ")
            file1.writelines(" SC2 TCP_Accelerated_Flow_Filter_0 \n")
            file1.writelines("%s\n" % self.tcpA_f0)
            file1.writelines("\n")
            self.step.genInfo(self.tcpA_f0)
            self.step.genInfo(" ** ** ** ** ** ** ")
            for key in self.tcpA_f0.keys():
                if key == "EXISTING":
                    tcpA_f0_exist0 = self.tcpA_f0[key]
                
            for za3 in tcpA_f0_exist0:
                getall_f0.append(za3[1])
            self.step.genInfo(" SC2 TCP_Accelerated_Filter_0_Flow ") 
            file1.writelines(" SC2 TCP_Accelerated_Filter_0_Flow. EXISTING value. \n")  
            file1.writelines("%s\n" % getall_f0)            
            self.step.genInfo(getall_f0)            
            
            #############################################
            
            file1.writelines("\n")
            file1.writelines("%s Traffic %s. Pull number %s TCP Accelerated Filter 1 Flows number\n" % (self.sp_names[0], self.traffic_number, z1))
            file1.writelines("\n")
            self.tcpA_f1 = self.postReatTimeState_Total_TCP_Accelerated_Filter_1_Flow(self.C_NE)
            self.step.genInfo(" SC2 TCP_Accelerated_Filter_1_Flow ")
            file1.writelines(" SC2 TCP_Accelerated_Flow_Filter_1 \n")
            file1.writelines("%s\n" % self.tcpA_f1)
            file1.writelines("\n")
            self.step.genInfo(self.tcpA_f1)
            self.step.genInfo(" ** ** ** ** ** ** ")            
            for key in self.tcpA_f1.keys():
                if key == "EXISTING":
                    tcpA_f1_exist1 = self.tcpA_f1[key]
                
            for za3 in tcpA_f1_exist1:
                getall_f1.append(za3[1])
            self.step.genInfo(" SC2 TCP_Accelerated_Filter_1_Flow ") 
            file1.writelines(" SC2 TCP_Accelerated_Filter_1_Flow. EXISTING value. \n")  
            file1.writelines("%s\n" % getall_f1)            
            self.step.genInfo(getall_f1)   
            
            #############################################
            
            file1.writelines("\n")
            file1.writelines("%s Traffic %s. Pull number %s TCP Accelerated Filter 2 Flows number\n" % (self.sp_names[0], self.traffic_number, z1))
            file1.writelines("\n")
            self.tcpA_f2 = self.postReatTimeState_Total_TCP_Accelerated_Filter_2_Flow(self.C_NE)
            self.step.genInfo(" SC2 TCP_Accelerated_Filter_2_Flow ")
            file1.writelines(" SC2 TCP_Accelerated_Flow_Filter_2 \n")
            file1.writelines("%s\n" % self.tcpA_f2)
            file1.writelines("\n")
            self.step.genInfo(self.tcpA_f2)
            self.step.genInfo(" ** ** ** ** ** ** ")               
            for key in self.tcpA_f2.keys():
                if key == "EXISTING":
                    tcpA_f2_exist2 = self.tcpA_f2[key]
                
            for za3 in tcpA_f2_exist2:
                getall_f2.append(za3[1])
            self.step.genInfo(" SC2 TCP_Accelerated_Filter_2_Flow ") 
            file1.writelines(" SC2 TCP_Accelerated_Filter_2_Flow. EXISTING value. \n")  
            file1.writelines("%s\n" % getall_f2)            
            self.step.genInfo(getall_f2)             
            
            
            ##############################################
            
            file1.writelines("\n")
            file1.writelines("%s Traffic %s. Pull number %s TCP Accelerated Filter 3 Flows number\n" % (self.sp_names[0], self.traffic_number, z1))
            file1.writelines("\n")
            self.tcpA_f3 = self.postReatTimeState_Total_TCP_Accelerated_Filter_3_Flow(self.C_NE)
            self.step.genInfo(" SC2 TCP_Accelerated_Filter_3_Flow ")
            file1.writelines(" SC2 TCP_Accelerated_Flow_Filter_3 \n")
            file1.writelines("%s\n" % self.tcpA_f3)
            file1.writelines("\n")
            self.step.genInfo(self.tcpA_f3)
            self.step.genInfo(" ** ** ** ** ** ** ")  
            
            for key in self.tcpA_f3.keys():
                if key == "EXISTING":
                    tcpA_f3_exist3 = self.tcpA_f3[key]
                
            for za3 in tcpA_f3_exist3:
                getall_f3.append(za3[1])
            self.step.genInfo(" SC2 TCP_Accelerated_Filter_3_Flow ") 
            file1.writelines(" SC2 TCP_Accelerated_Filter_3_Flow. EXISTING value. \n")  
            file1.writelines("%s\n" % getall_f3)            
            self.step.genInfo(getall_f3) 

            
            
            ####################################################
            
            file1.writelines("\n")
            file1.writelines("%s Traffic %s. Pull number %s TCP Not Accelerated Filter 0 Flows number\n" % (self.sp_names[0], self.traffic_number, z1))
            file1.writelines("\n")
            self.tcpNA_f0 = self.postReatTimeState_TCP_NOT_Accelerated_Filter_0_Flow(self.C_NE)
            self.step.genInfo(" SC2 TCP_NOT_Accelerated_Filter_0_Flow ")
            file1.writelines(" SC2 TCP_NOT_Accelerated_Filter_0_Flow \n")
            file1.writelines("%s\n" % self.tcpNA_f0)
            file1.writelines("\n")
            self.step.genInfo(self.tcpNA_f0)
            self.step.genInfo(" ** ** ** ** ** ** ")
            for key in self.tcpNA_f0.keys():
                if key == "EXISTING":
                    tcpNA_f0_exist0 = self.tcpNA_f0[key]
                
            for za3 in tcpNA_f0_exist0:
                getall_NA_f0.append(za3[1])
            self.step.genInfo(" SC2 TCP_NOT_Accelerated_Filter_0_Flow ") 
            file1.writelines(" SC2 TCP_NOT_Accelerated_Filter_0_Flow. EXISTING value. \n")  
            file1.writelines("%s\n" % getall_NA_f0)            
            self.step.genInfo(getall_NA_f0)             

            ######################################################
            
            file1.writelines("\n")
            file1.writelines("%s Traffic %s. Pull number %s TCP Not Accelerated Filter 1 Flows number\n" % (self.sp_names[0], self.traffic_number, z1))
            file1.writelines("\n")
            self.tcpNA_f1 = self.postReatTimeState_TCP_NOT_Accelerated_Filter_1_Flow(self.C_NE)
            self.step.genInfo(" SC2 TCP_NOT_Accelerated_Filter_1_Flow ")
            file1.writelines(" SC2 TCP_NOT_Accelerated_Filter_1_Flow \n")
            file1.writelines("%s\n" % self.tcpNA_f1)
            file1.writelines("\n")
            self.step.genInfo(self.tcpNA_f1)
            self.step.genInfo(" ** ** ** ** ** ** ")            
            for key in self.tcpNA_f1.keys():
                if key == "EXISTING":
                    tcpNA_f1_exist1 = self.tcpNA_f1[key]
                
            for za3 in tcpNA_f1_exist1:
                getall_NA_f1.append(za3[1])
            self.step.genInfo(" SC2 TCP_NOT_Accelerated_Filter_1_Flow ") 
            file1.writelines(" SC2 TCP_NOT_Accelerated_Filter_1_Flow. EXISTING value. \n")  
            file1.writelines("%s\n" % getall_NA_f1)            
            self.step.genInfo(getall_NA_f1)            
            
            
            ######################################################
            
            file1.writelines("\n")
            file1.writelines("%s Traffic %s. Pull number %s TCP Not Accelerated Filter 2 Flows number\n" % (self.sp_names[0], self.traffic_number, z1))
            file1.writelines("\n")
            self.tcpNA_f2 = self.postReatTimeState_TCP_NOT_Accelerated_Filter_2_Flow(self.C_NE)
            self.step.genInfo(" SC2 TCP_NOT_Accelerated_Filter_2_Flow ")
            file1.writelines(" SC2 TCP_NOT_Accelerated_Filter_2_Flow \n")
            file1.writelines("%s\n" % self.tcpNA_f2)
            file1.writelines("\n")
            self.step.genInfo(self.tcpNA_f2)
            self.step.genInfo(" ** ** ** ** ** ** ")         
            for key in self.tcpNA_f2.keys():
                if key == "EXISTING":
                    tcpNA_f2_exist2 = self.tcpNA_f2[key]
                
            for za3 in tcpNA_f2_exist2:
                getall_NA_f2.append(za3[1])
            self.step.genInfo(" SC2 TCP_NOT_Accelerated_Filter_2_Flow ") 
            file1.writelines(" SC2 TCP_NOT_Accelerated_Filter_2_Flow. EXISTING value. \n")  
            file1.writelines("%s\n" % getall_NA_f2)            
            self.step.genInfo(getall_NA_f2)


            ######################################################
            
            file1.writelines("\n")
            file1.writelines("%s Traffic %s. Pull number %s TCP Not Accelerated Filter 3 Flows number\n" % (self.sp_names[0], self.traffic_number, z1))
            file1.writelines("\n")
            self.tcpNA_f3 = self.postReatTimeState_TCP_NOT_Accelerated_Filter_3_Flow(self.C_NE)
            self.step.genInfo(" SC2 TCP_NOT_Accelerated_Filter_3_Flow ")
            file1.writelines(" SC2 TCP_NOT_Accelerated_Filter_3_Flow \n")
            file1.writelines("%s\n" % self.tcpNA_f3)
            file1.writelines("\n")
            self.step.genInfo(self.tcpNA_f3)
            self.step.genInfo(" ** ** ** ** ** ** ")
            for key in self.tcpNA_f3.keys():
                if key == "EXISTING":
                    tcpNA_f3_exist3 = self.tcpNA_f3[key]
                
            for za3 in tcpNA_f3_exist3:
                getall_NA_f3.append(za3[1])
            self.step.genInfo(" SC2 TCP_NOT_Accelerated_Filter_3_Flow ") 
            file1.writelines(" SC2 TCP_NOT_Accelerated_Filter_3_Flow. EXISTING value. \n")  
            file1.writelines("%s\n" % getall_NA_f3)            
            self.step.genInfo(getall_NA_f3)            
            
            ##################################################
            ##################################################
            self.step.genStep(" Calculate which way has correct TCP NOT Accelerated flow ")
            file1.writelines("\n Calculate which way has correct TCP NOT Accelerated flow \n")
            
            self.step.genStep(" Following is verification on SC2 ")
            file1.writelines("\n ######################################### \n") 
            file1.writelines("\n Following is verification on SC2 \n")
            self.step.genInfo(" SC2 ")
            A_f3_minus_f0 = 0
            for x10 in range(len(tcpA_f3_exist3)):
                A_f3_minus_f0 = tcpA_f3_exist3[x10][1] - tcpA_f0_exist0[x10][1]
                self.step.genInfo("\n NOT Accelerated = Accelerated filter 3 - Accelerated filter0 \n")
                self.step.genInfo("%s \n" % A_f3_minus_f0)
                file1.writelines("\n NOT Accelerated = Accelerated filter 3 - Accelerated filter0 \n")
                file1.writelines("%s \n" % A_f3_minus_f0)
                A_f3_minus_f0_lst.append(A_f3_minus_f0)
                self.step.genInfo("%s \n" % A_f3_minus_f0_lst)
                file1.writelines("%s \n" % A_f3_minus_f0_lst)
            
            
                self.step.genInfo("Total TCP flows = %s" % tcpA_f3_exist3[x10][1])
                self.step.genInfo("Accelerated = %s" % tcpA_f0_exist0[x10][1])
                self.step.genInfo("NOT Accelerated = %s" % A_f3_minus_f0)
                self.step.genInfo("NOT Accelerated Filter 3 = %s" % tcpNA_f3_exist3[x10][1])
                file1.writelines("Total TCP flows = %s" % tcpA_f3_exist3[x10][1])
                file1.writelines("  Accelerated = %s" % tcpA_f0_exist0[x10][1])
                file1.writelines("  NOT Accelerated = %s" % A_f3_minus_f0)
                file1.writelines("  Not Accelerated Filter 3 = %s" % tcpNA_f3_exist3[x10][1])
                
                
                acce_TCP = int(tcpA_f0_exist0[x10][1])
                Not_acce_TCP = int(tcpNA_f3_exist3[x10][1])
                if acce_TCP != 0:
                    a_percent = Not_acce_TCP/acce_TCP
                    self.step.genInfo(" SC2: Total TCP flows = %s, Not_acce_TCP = %s, acce_TCP = %s, percent = %s , pull number = %s" % (tcpA_f3_exist3[x10][1],tcpNA_f3_exist3[x10][1],tcpA_f0_exist0[x10][1],a_percent,z1))
                    file1.writelines("\n") 
                    file1.writelines("   *** When pull time = %s, SC2 NOT TCP_Accelerated = %s, TCP_Accelerated = %s, percent = %s, total Flows = %s \n" % (z1,tcpNA_f3_exist3[x10][1],tcpA_f0_exist0[x10][1],a_percent,tcpA_f3_exist3[x10][1]))                     
                    #file1.writelines("\n")
                    A_f3_minus_f0 = 0                    
                elif acce_TCP == 0:
                    a_percent = 0
                    #self.step.genInfo(" SC2 Accelerated TCP flow is 0. All TCP traffic is NOT accelerated. \n")
                    self.step.genInfo("   *** When pull time = %s, SC2 NOT TCP_Accelerated = %s, TCP_Accelerated = %s,percent = %s, total Flows = %s \n" % (z1,tcpNA_f3_exist3[x10][1],tcpA_f0_exist0[x10][1],a_percent,tcpA_f3_exist3[x10][1]))      
                    file1.writelines("\n")
                    #file1.writelines(" SC2 Accelerated TCP flow is 0. All TCP traffic is NOT accelerated. \n")
                    file1.writelines("   *** When pull time = %s, SC2 NOT TCP_Accelerated = %s, TCP_Accelerated = %s, percent = %s, total Flows = %s \n" % (z1,tcpNA_f3_exist3[x10][1],tcpA_f0_exist0[x10][1],a_percent,tcpA_f3_exist3[x10][1]))             
                    A_f3_minus_f0 = 0               
                else:
                    pass
                
            
            
            
            ##################################################
            self.step.genStep(" Wait %s seconds " % self.wait_time)
            file1.writelines("\n")
            file1.writelines(" Wait %s seconds\n" % self.wait_time)
            file1.writelines("\n")
            time.sleep(5)
            self.step.genStep(" LOOP NUMBER ENDS = %s" % z1) 
            
                
               
        #time.sleep(10)        
        file1.close()
        
              
        
        
        
        
        
        
        
        
        
        
        

        
    def tearDown(self):
        try:
            self.step.genStep("Restore changes.")
            list(map(lambda x: x.close(), self.spsessions))
            
        except Exception as e:
            self.step.genWarning("Exception: %s" % e) 

        
        
        
        
