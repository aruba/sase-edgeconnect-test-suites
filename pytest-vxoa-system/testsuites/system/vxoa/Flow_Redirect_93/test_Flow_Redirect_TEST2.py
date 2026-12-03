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
    pytest.mark.flowRedirect_tcp1W_93_TEST2
]

class TestFlowRedirect_TEST_2(SystemFlowRedirect_93_Temp, TestCase):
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
        getall_A = []
        getall_B = []
        getall_C = []
        
        getall_Aa = []
        getall_Ba = []
        getall_Ca = []
        
        d1 = date.today()
        self.step.genInfo(d1)

        now = datetime.now()
        self.step.genInfo(now)
        current_time = now.strftime("%H:%M:%S")
        file1 = open("FlowRedirect_traffic_%s_%s_waitTime_%s.txt" % (self.traffic_number,d1,self.wait_time), "w")
        
        
        for z1 in range(int(self.LoopNumber)):
            self.step.genStep(" LOOP NUMBER STARTS = %s" % z1)
            file1.writelines("\n")
            file1.writelines("%s\n" % now)
            file1.writelines("%s Traffic %s. Pull number %s TCP Accelerated Flows number\n" % (self.sp_names[0], self.traffic_number, z1))
            file1.writelines("\n")
            self.a1 = self.postReatTimeState_TCP_Accelerated_Flow(self.A_NE)
            self.step.genInfo(" FD-1 TCP_Accelerated_Flow ")
            file1.writelines(" FD-1 TCP_Accelerated_Flow \n")
            file1.writelines("%s\n" % self.a1)
            file1.writelines("\n")
            self.step.genInfo(self.a1)
            self.step.genInfo(" ** ** ** ** ** ** ")
            self.a2 = self.postReatTimeState_TCP_Accelerated_Flow(self.B_NE)
            self.step.genInfo(" FD-2 TCP_Accelerated_Flow ")
            file1.writelines(" FD-2 TCP_Accelerated_Flow \n")
            file1.writelines("%s\n" % self.a2)
            file1.writelines("\n")
            self.step.genInfo(self.a2)
            self.step.genInfo(" ** ** ** ** ** ** ")
            self.a3 = self.postReatTimeState_TCP_Accelerated_Flow(self.C_NE)
            self.step.genInfo(" SC2 TCP_Accelerated_Flow ")
            file1.writelines(" SC2 TCP_Accelerated_Flow \n")
            file1.writelines("%s\n" % self.a3)
            file1.writelines("\n")
            self.step.genInfo(self.a3)
            self.step.genInfo(" ** ** ** ** ** ** ")
        
            #################################################
            for key in self.a1.keys():
                if key == "EXISTING":
                    data3sec_A = self.a1[key]
            self.step.genInfo(data3sec_A) 
         
            for z in data3sec_A:
                getall_A.append(z[1])
            self.step.genInfo(" FD-1 TCP_Accelerated_Flow. EXISTING value.")  
            file1.writelines(" FD-1 TCP_Accelerated_Flow. EXISTING value. \n")  
            file1.writelines("%s\n" % getall_A)
            self.step.genInfo(getall_A)
        
            #################################################
            for key in self.a2.keys():
                if key == "EXISTING":
                    data3sec_B = self.a2[key]
                
            for z in data3sec_B:
                getall_B.append(z[1])
            self.step.genInfo(" FD-2 TCP_Accelerated_Flow ") 
            file1.writelines(" FD-2 TCP_Accelerated_Flow. EXISTING value. \n")  
            file1.writelines("%s\n" % getall_B)            
            self.step.genInfo(getall_B)
  
            #################################################
            for key in self.a3.keys():
                if key == "EXISTING":
                    data3sec_C = self.a3[key]
                
            for z in data3sec_C:
                getall_C.append(z[1])
            self.step.genInfo(" SC2 TCP_Accelerated_Flow ")  
            file1.writelines(" SC2 TCP_Accelerated_Flow. EXISTING value. \n")  
            file1.writelines("%s\n" % getall_C)            
            self.step.genInfo(getall_C)
            
            ##################################################
            ##################################################
            file1.writelines("\n")
            file1.writelines("%s Traffic %s. Pull number %s TCP NOT Accelerated Flows number\n" % (self.sp_names[0], self.traffic_number, z1))
            file1.writelines("\n")
            self.aa1 = self.postReatTimeState_TCP_NOT_Accelerated_Flow(self.A_NE)
            self.step.genInfo(" FD-1 TCP_NOT_Accelerated_Flow ")
            file1.writelines(" FD-1 TCP_NOT_Accelerated_Flow \n")
            file1.writelines("%s\n" % self.aa1)
            file1.writelines("\n")
            self.step.genInfo(self.aa1)
            self.step.genInfo(" ** ** ** ** ** ** ")
            self.aa2 = self.postReatTimeState_TCP_NOT_Accelerated_Flow(self.B_NE)
            self.step.genInfo(" FD-2 TCP_NOT_Accelerated_Flow ")
            file1.writelines(" FD-2 TCP_NOT_Accelerated_Flow \n")
            file1.writelines("%s\n" % self.aa2)
            file1.writelines("\n")
            self.step.genInfo(self.aa2)
            self.step.genInfo(" ** ** ** ** ** ** ")
            self.aa3 = self.postReatTimeState_TCP_NOT_Accelerated_Flow(self.C_NE)
            self.step.genInfo(" SC2 TCP_NOT_Accelerated_Flow ")
            file1.writelines(" SC2 TCP_NOT_Accelerated_Flow \n")
            file1.writelines("%s\n" % self.aa3)
            file1.writelines("\n")
            self.step.genInfo(self.aa3)
            self.step.genInfo(" ** ** ** ** ** ** ")
        
            #################################################
            for key in self.aa1.keys():
                if key == "EXISTING":
                    data3sec_Aa = self.aa1[key]
            self.step.genInfo(data3sec_Aa) 
         
            for za1 in data3sec_Aa:
                getall_Aa.append(za1[1])
            self.step.genInfo(" FD-1 TCP_NOT_Accelerated_Flow ")
            file1.writelines(" FD-1 TCP_NOT_Accelerated_Flow. EXISTING value. \n")  
            file1.writelines("%s\n" % getall_Aa)
            self.step.genInfo(getall_Aa)
        
            #################################################
            for key in self.aa2.keys():
                if key == "EXISTING":
                    data3sec_Ba = self.aa2[key]
                
            for za2 in data3sec_Ba:
                getall_Ba.append(za2[1])
            self.step.genInfo(" FD-2 TCP_NOT_Accelerated_Flow ") 
            file1.writelines(" FD-2 TCP_NOT_Accelerated_Flow. EXISTING value. \n")  
            file1.writelines("%s\n" % getall_Ba)
            self.step.genInfo(getall_Ba)
  
            #################################################
            for key in self.aa3.keys():
                if key == "EXISTING":
                    data3sec_Ca = self.aa3[key]
                
            for za3 in data3sec_Ca:
                getall_Ca.append(za3[1])
            self.step.genInfo(" SC2 TCP_NOT_Accelerated_Flow ") 
            file1.writelines(" SC2 TCP_NOT_Accelerated_Flow. EXISTING value. \n")  
            file1.writelines("%s\n" % getall_Ca)            
            self.step.genInfo(getall_Ca)
            
             
            
            
            ##################################################
            ##################################################
            ##################################################

            self.step.genStep(" Following is verification on FD-1 ")
            file1.writelines("\n ######################################### \n")
            file1.writelines("\n Following is verification on FD-1 \n")
            self.step.genInfo(" FD-1 ")
            self.step.genInfo(data3sec_Aa)
            self.step.genInfo(data3sec_A)
            
            FD_acce_TCP_total = 0 
            FD_not_acce_TCP_total = 0
            FD_percent = 0
            for y1 in range(len(data3sec_Aa)):
                if data3sec_Aa[y1][1] > 2:
                    self.step.genInfo(data3sec_Aa[y1][1])
                    self.step.genInfo(data3sec_A[y1][1])
                    FD_not_acce_TCP_total = int(data3sec_Aa[y1][1])
                    FD_not_acce_after2 = FD_not_acce_TCP_total - 2
                    FD_acce_TCP_total = int(data3sec_A[y1][1])
                    if FD_acce_TCP_total != 0:
                        FD_percent = FD_not_acce_after2/FD_acce_TCP_total
                        self.step.genInfo(" FD-1: FD_acce_TCP_total = %s, FD_not_acce_TCP_total = %s, FD_percent = %s , pull number = %s, total TCL = %s Write to file \n" % (FD_acce_TCP_total, FD_not_acce_after2,FD_percent,z1,data3sec_C[y1][1]))
                        file1.writelines("\n") 
                        file1.writelines("   *** When pull time = %s, FD-1 NOT TCP_Accelerated flow = %s, TCP_Accelerated flow = %s, percent = %s, total TCL = %s " % (z1,FD_not_acce_after2,FD_acce_TCP_total,FD_percent,data3sec_C[y1][1]))                     
                        file1.writelines("\n")
                    elif FD_acce_TCP_total == 0 and FD_not_acce_TCP_total > 2:
                        FD_percent = 0
                        self.step.genInfo(" FD-1 Accelerated TCP flow is 0. All TCP traffic is NOT accelerated. \n")
                        self.step.genInfo("   *** When pull time = %s, FD-1 NOT TCP_Accelerated flow = %s, TCP_Accelerated flow = %s, total TCL = %s \n" % (z1,FD_not_acce_TCP_total,FD_acce_TCP_total,data3sec_C[y1][1]))      
                        file1.writelines("\n")
                        file1.writelines(" FD-1 Accelerated TCP flow is 0. All TCP traffic is NOT accelerated. \n")
                        file1.writelines("   *** When pull time = %s, FD-1 NOT TCP_Accelerated flow = %s, TCP_Accelerated flow = %s, percent = %s, total TCL = %s \n" % (z1,FD_not_acce_TCP_total,FD_acce_TCP_total,FD_percent,data3sec_C[y1][1]))             
                    else:
                        pass                    
                        
            
            #####################################################################
            self.step.genStep(" Following is verification on FD-2 ")
            file1.writelines("\n ######################################### \n") 
            file1.writelines("\n Following is verification on FD-2 \n")
            self.step.genInfo(" FD-2 ")
            self.step.genInfo(data3sec_Ba)
            self.step.genInfo(data3sec_B)
            
            FD2_acce_TCP_total = 0 
            FD2_not_acce_TCP_total = 0
            FD2_percent = 0            
            for y1 in range(len(data3sec_Ba)): 
                if data3sec_Ba[y1][1] > 2:
                    self.step.genInfo(data3sec_Ba[y1][1])
                    self.step.genInfo(data3sec_B[y1][1])
                    FD2_not_acce_TCP_total = int(data3sec_Ba[y1][1])
                    FD2_not_acce_after2 = FD2_not_acce_TCP_total - 2
                    FD2_acce_TCP_total = int(data3sec_B[y1][1])
                    if FD2_acce_TCP_total != 0:
                        FD2_percent = FD2_not_acce_after2/FD2_acce_TCP_total
                        self.step.genInfo(" FD-2: FD2_acce_TCP_total = %s, FD2_not_acce_TCP_total = %s, FD2_percent = %s , pull number = %s, total TCL = %s Write to file" % (FD2_acce_TCP_total,FD2_not_acce_after2,FD2_percent,z1,data3sec_C[y1][1]))
                        file1.writelines("\n") 
                        file1.writelines("   *** When pull time = %s, FD-2 NOT TCP_Accelerated flow = %s, TCP_Accelerated flow = %s, percent = %s, total TCL = %s \n" % (z1,FD2_not_acce_after2,FD2_acce_TCP_total,FD2_percent,data3sec_C[y1][1]))                     
                        #file1.writelines("\n")    
                    elif FD2_acce_TCP_total == 0 and FD2_not_acce_TCP_total > 2:
                        FD2_percent = 0
                        self.step.genInfo(" FD-2 Accelerated TCP flow is 0. All TCP traffic is NOT accelerated. \n")
                        self.step.genInfo("   *** When pull time = %s, FD-2 NOT TCP_Accelerated flow = %s, TCP_Accelerated flow = %s,percent = %s, total TCL = %s \n" % (z1,FD2_not_acce_TCP_total,FD2_acce_TCP_total,FD2_percent,data3sec_C[y1][1]))      
                        file1.writelines("\n")
                        file1.writelines(" FD-2 Accelerated TCP flow is 0. All TCP traffic is NOT accelerated. \n")
                        file1.writelines("   *** When pull time = %s, FD-2 NOT TCP_Accelerated flow = %s, TCP_Accelerated flow = %s, percent = %s, total TCL = %s \n" % (z1,FD2_not_acce_TCP_total,FD2_acce_TCP_total,FD2_percent,data3sec_C[y1][1]))             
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
        
        self.A_total = len(getall_A)
        self.step.genInfo(self.A_total)
        self.B_total = len(getall_B)
        self.step.genInfo(self.B_total)
        self.C_total = len(getall_C)
        self.step.genInfo(self.C_total)
       
        self.step.genInfo(" ################################################## ")
        self.A_total = len(getall_Aa)
        self.step.genInfo(self.A_total)
        self.B_total = len(getall_Ba)
        self.step.genInfo(self.B_total)
        self.C_total = len(getall_Ca)
        self.step.genInfo(self.C_total)        
        
        
        
        
        
        
        
        
        
        
        

        
    def tearDown(self):
        try:
            self.step.genStep("Restore changes.")
            list(map(lambda x: x.close(), self.spsessions))
            
        except Exception as e:
            self.step.genWarning("Exception: %s" % e) 

        
        
        
        
