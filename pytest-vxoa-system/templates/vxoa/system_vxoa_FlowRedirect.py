from api.cli.flowscli import FlowsCli
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *
from api.common.cli_dependency import *
from testsuites.system.common.Flowlib import *
from testsuites.system.common.system_helpers import FlowsHelpers
from testsuites.system.common.system_mega_tun_helpers import *
#from testsuites.system.common.spirent_helpers import *
from api.common.vrcli import *
from testsuites.system.common.TelnetTools import *
#from StcPython import StcPython
#from testsuites.system.common.OSPF_SP_lib import *
#from testsuites.system.common.OSPF_VR_lib import *
import pdb
import os
import sys
import random, time, re
from api.common.gms_dependency import *
#from testsuites.system.common.system_helpers import FlowsHelpers
from testsuites.system.common.system_helpers import ChangeApplianceModeHelpers
#from api.cli.flowscli import FlowsCli
from datetime import date
from datetime import datetime


#os.environ['PYTHONPATH']='/home/jenkins/Spirent/Spirent_TestCenter_5.19/Spirent_TestCenter_Application_Linux/API/Python:/home/jenkins/workspace/cindy_test/tools:/home/jenkins/workspace/cindy_test/selenium/tools/:/home/jenkins/workspace/cindy_test/sdwan_vm_deploy/utilities/'
#from StcPython import StcPython

class SystemFlowRedirect_93_Temp(FlowsHelpers, unittest.TestCase):
    """
    This is a template for Hardware testing test case 1.
    author: cchao
    """

    # Overload the 'init' method to initialize or change variable

    def init(self):
        #self.sp_names = ['nss-ecus', 'nss-ecxl', 'nss-ecxl-p']
        #self.sp_names = ['NSS2-ecxlp25G']
        #self.routerId = "<redacted-ip>"
        #self.peer_ip = '<redacted-ip>'
        self.spirent_adv_expected = 27

    def setUp(self):
        self.step = StepGenerator(self.__class__.__doc__)
        self.step.genInfo(" DRIVEDATA_FILE = %s" % os.environ['DRIVEDATA_FILE'])
        #self.drive_data = LoadDriveData.getDriveData(os.path.dirname(sys.modules[self.__class__.__module__].__file__) + "/drivedata.csv")
        self.drive_data = LoadDriveData.getDriveData(os.path.dirname(sys.modules[self.__class__.__module__].__file__) + "/%s" % os.environ['DRIVEDATA_FILE'])
        self.LoopNumber = os.environ['LOOP_NUMBER']
        self.wait_time = os.environ['WaitTime']
        self.step.genInfo(" ====================== drive data ======================= ")
        self.sp_names = []
        
        self.sp_names = self.drive_data["appliance_name"]
        self.step.genInfo("sp_names = %s" % self.sp_names)
        
        version1 = os.environ['Appliance_Version']

       
        self.labels = self.drive_data["Labels"]
       
       
       
        self.wan_switch1 = self.drive_data["wan_switch1"]
        self.step.genInfo("wan_switch1 = %s" % self.wan_switch1)
        self.wan_switch2 = self.drive_data["wan_switch2"]
        self.step.genInfo("wan_switch2 = %s" % self.wan_switch2)
        self.lan_switch1 = self.drive_data["lan_switch1"]
        self.step.genInfo("lan_switch1 = %s" % self.lan_switch1)
        self.lan_switch2 = self.drive_data["lan_switch2"]        
        self.step.genInfo("lan_switch2 = %s" % self.lan_switch2)        
        self.wan_switch3 = self.drive_data["wan_switch3"]        
        self.step.genInfo("wan_switch3 = %s" % self.wan_switch3)
        self.lan_switch3 = self.drive_data["lan_switch3"]        
        self.step.genInfo("lan_switch3 = %s" % self.lan_switch3)
        
        
        self.use_nexus_twan = self.drive_data["use_nexus_twan"][0]        
        self.step.genInfo("use_nexus_twan = %s" % self.use_nexus_twan)
        self.use_arista_tlan = self.drive_data["use_arista_tlan"][0]        
        self.step.genInfo("use_arista_tlan = %s" % self.use_arista_tlan)
        self.use_cisco_3850P_wan = self.drive_data["use_cisco_3850P_wan"][0]        
        self.step.genInfo("use_cisco_3850P_wan = %s" % self.use_cisco_3850P_wan)
        self.use_cisco_3850N_lan = self.drive_data["use_cisco_3850N_lan"][0]        
        self.step.genInfo("use_cisco_3850N_lan = %s" % self.use_cisco_3850N_lan)
        self.use_cisco_3850_4_wan = self.drive_data["use_cisco_3850_4_wan"][0]        
        self.step.genInfo("use_cisco_3850_4_wan = %s" % self.use_cisco_3850_4_wan)
        self.use_cisco_3850_5_lan = self.drive_data["use_cisco_3850_5_lan"][0]        
        self.step.genInfo("use_cisco_3850_5_lan = %s" % self.use_cisco_3850_5_lan)
        
 
        self.rtrDic1 = {}
        self.A1_interface_ip_nexthop = self.drive_data["A1_interface_ip_nexthop"]
        self.A1_interface_ip_nexthop_long = len(self.A1_interface_ip_nexthop)
        if self.A1_interface_ip_nexthop_long > 1:
            for a in range(0,self.A1_interface_ip_nexthop_long,4):
                b = a
                c = a
                c = c+1
                b = b+3
                self.rtrDic1.update({'%s' % self.A1_interface_ip_nexthop[a]:self.A1_interface_ip_nexthop[c:b]})
        self.step.genInfo(" ***** Following is rtrDic1. *****")
        self.step.genInfo(self.rtrDic1)               
        
        
        self.rtrDic2 = {}
        self.A2_interface_ip_nexthop = self.drive_data["A2_interface_ip_nexthop"]
        self.A2_interface_ip_nexthop_long = len(self.A2_interface_ip_nexthop)
        if self.A2_interface_ip_nexthop_long > 1:
            for a in range(0,self.A2_interface_ip_nexthop_long,4):
                b = a
                c = a
                c = c+1
                b = b+3
                self.rtrDic1.update({'%s' % self.A2_interface_ip_nexthop[a]:self.A2_interface_ip_nexthop[c:b]})
        self.step.genInfo(" ***** Following is rtrDic2. *****")
        self.step.genInfo(self.rtrDic2)                       
        
        
        
        self.rtrDic3 = {}
        self.A3_interface_ip_nexthop = self.drive_data["A3_interface_ip_nexthop"]
        self.A3_interface_ip_nexthop_long = len(self.A3_interface_ip_nexthop)
        if self.A3_interface_ip_nexthop_long > 1:
            for a in range(0,self.A3_interface_ip_nexthop_long,4):
                b = a
                c = a
                c = c+1
                b = b+3
                self.rtrDic1.update({'%s' % self.A3_interface_ip_nexthop[a]:self.A3_interface_ip_nexthop[c:b]})
        self.step.genInfo(" ***** Following is rtrDic3. *****")
        self.step.genInfo(self.rtrDic3)            
        
        ###########################################
        self.step.genInfo(" sp_names = %s" % self.sp_names)
        self.step.genStep(" Login all 3 appliances ")
        
        self.init()
        #self.sp_names = ['nss-ecxl-p-25G-FD-2']
        self.sps = []
        self.step.genInfo(self.sp_names)
        for name in self.sp_names:
            sp_conf = ApMgmGlobals.getApplianceByIndex(name)
            self.sps.append(sp_conf)
        self.spsessions = [ApplianceSession(x) for x in self.sps]
        #self.spsession_shell = ApplianceSession(self.sps[0])
        #applianceCliToShell(self.spsession_shell)
        #self.spsession_shell1 = ApplianceSession(self.sps[0])
        #applianceCliToShell(self.spsession_shell1)
        
        self.gmsrest = GmsRest()
        self.fCli = FlowsCli()
        
        self.A_NE = "20.NE"
        self.B_NE = "24.NE"
        self.C_NE = "10.NE"
        
        self.traffic_number = os.environ['Traffic_Number']
        self.step.genInfo("Traffic Number = %s" % self.traffic_number)
        self.traffic_directory = {'5K':'FlowRedirect5K_1\HTTP_Test-Test_0002', '10K':'FlowRedirect10K_1\HTTP_Test-Test_0002', '15K':'FlowRedirect15K_1\HTTP_Test-Test_0002', '20K':'FlowRedirect20K_1\HTTP_Test-Test_0002',\
        '25K':'FlowRedirect25K_1\HTTP_Test-Test_0002', '30K':'FlowRedirect30K_1\HTTP_Test-Test_0002', '35K':'FlowRedirect35K_1\HTTP_Test-Test_0002', \
        '40K':'FlowRedirect40K_1\HTTP_Test-Test_0002', '45K':'FlowRedirect45K_1\HTTP_Test-Test_0002', '50K':'FlowRedirect50K_1\HTTP_Test-Test_0002', \
        '55K':'FlowRedirect55K_1\HTTP_Test-Test_0002', '60K':'FlowRedirect60K_1\HTTP_Test-Test_0002'}
        
        for key in self.traffic_directory.keys():
            if key == self.traffic_number:
                self.directoryT = self.traffic_directory[key]
        
        ##################################################
        #login window, go to directory to kick off tcl 
        '''
        self.testbed = GmsTestGlobals().getTestbed()
        self.wins = self.testbed.components(role='wincli')
        self.win_sessions = [WinSession(x) for x in self.wins]
        self.win_out1 = self.win_sessions[0].execute("cd %s" % self.directoryT)
        self.step.genInfo(self.win_out1)
        self.win_out2 = self.win_sessions[0].execute('pwd')
        self.step.genInfo(self.win_out2)
        
        output = self.win_sessions[0].execute('tclsh.exe ./test.tcl', timeout=2)
        self.step.genInfo(output)
        '''
        
        
       

    def start_TCL_Traffic(self):
        self.step.genStep("Start TCL traffic.")
        output = self.win_sessions[0].execute('tclsh.exe ./test.tcl', timeout=2)
        self.step.genInfo(output)


    def postReatTimeState_TCP_Accelerated_Flow(self,nenum):
        if nenum == "self.A_NE":
            x = 0
        elif nenum == "self.B_NE":
            x = 1
        else:
            x = 2
            
            
        atcp = {"type":"flow","name":"0","filter":"3"}
        
        self.out1 = postGmsRestSession(GmsRestURL.GMS_REALTIMESTATS % nenum,atcp)
        return self.out1
        
    
    def postReatTimeState_Total_TCP_Accelerated_Filter_0_Flow(self,nenum):
        if nenum == "self.A_NE":
            x = 0
        elif nenum == "self.B_NE":
            x = 1
        else:
            x = 2    
    
        NATcp = {
            "filter": "0",
            "name": "0",
            "type": "flow"
        }
        
        #self.out2 = postGmsRestSession(GmsRestURL.GMS_REALTIMESTATS_NEPK % nenum, NATcp)
        self.out2 = postGmsRestSession(GmsRestURL.GMS_REALTIMESTATS % nenum, NATcp)
        return self.out2


    def postReatTimeState_Total_TCP_Accelerated_Filter_1_Flow(self,nenum):
        if nenum == "self.A_NE":
            x = 0
        elif nenum == "self.B_NE":
            x = 1
        else:
            x = 2    
    
        NATcp = {
            "filter": "1",
            "name": "0",
            "type": "flow"
        }
        
        #self.out2 = postGmsRestSession(GmsRestURL.GMS_REALTIMESTATS_NEPK % nenum, NATcp)
        self.out2 = postGmsRestSession(GmsRestURL.GMS_REALTIMESTATS % nenum, NATcp)
        return self.out2

 
    def postReatTimeState_Total_TCP_Accelerated_Filter_2_Flow(self,nenum):
        if nenum == "self.A_NE":
            x = 0
        elif nenum == "self.B_NE":
            x = 1
        else:
            x = 2    
    
        NATcp = {
            "filter": "2",
            "name": "0",
            "type": "flow"
        }
        
        #self.out2 = postGmsRestSession(GmsRestURL.GMS_REALTIMESTATS_NEPK % nenum, NATcp)
        self.out2 = postGmsRestSession(GmsRestURL.GMS_REALTIMESTATS % nenum, NATcp)
        return self.out2


    def postReatTimeState_Total_TCP_Accelerated_Filter_3_Flow(self,nenum):
        if nenum == "self.A_NE":
            x = 0
        elif nenum == "self.B_NE":
            x = 1
        else:
            x = 2    
    
        NATcp = {
            "filter": "3",
            "name": "0",
            "type": "flow"
        }
        
        #self.out2 = postGmsRestSession(GmsRestURL.GMS_REALTIMESTATS_NEPK % nenum, NATcp)
        self.out2 = postGmsRestSession(GmsRestURL.GMS_REALTIMESTATS % nenum, NATcp)
        return self.out2


    def postReatTimeState_TCP_NOT_Accelerated_Filter_0_Flow(self,nenum):
        if nenum == "self.A_NE":
            x = 0
        elif nenum == "self.B_NE":
            x = 1
        else:
            x = 2    
    
        NATcp = {
            "filter": "0",
            "name": "1",
            "type": "flow"
        }
        
        #self.out2 = postGmsRestSession(GmsRestURL.GMS_REALTIMESTATS_NEPK % nenum, NATcp)
        self.out2 = postGmsRestSession(GmsRestURL.GMS_REALTIMESTATS % nenum, NATcp)
        return self.out2
        
        
    def postReatTimeState_TCP_NOT_Accelerated_Filter_1_Flow(self,nenum):
        if nenum == "self.A_NE":
            x = 0
        elif nenum == "self.B_NE":
            x = 1
        else:
            x = 2    
    
        NATcp = {
            "filter": "1",
            "name": "1",
            "type": "flow"
        }
        
        #self.out2 = postGmsRestSession(GmsRestURL.GMS_REALTIMESTATS_NEPK % nenum, NATcp)
        self.out2 = postGmsRestSession(GmsRestURL.GMS_REALTIMESTATS % nenum, NATcp)
        return self.out2        


    def postReatTimeState_TCP_NOT_Accelerated_Filter_2_Flow(self,nenum):
        if nenum == "self.A_NE":
            x = 0
        elif nenum == "self.B_NE":
            x = 1
        else:
            x = 2    
    
        NATcp = {
            "filter": "2",
            "name": "1",
            "type": "flow"
        }
        
        #self.out2 = postGmsRestSession(GmsRestURL.GMS_REALTIMESTATS_NEPK % nenum, NATcp)
        self.out2 = postGmsRestSession(GmsRestURL.GMS_REALTIMESTATS % nenum, NATcp)
        return self.out2


    def postReatTimeState_TCP_NOT_Accelerated_Filter_3_Flow(self,nenum):
        if nenum == "self.A_NE":
            x = 0
        elif nenum == "self.B_NE":
            x = 1
        else:
            x = 2    
    
        NATcp = {
            "filter": "3",
            "name": "1",
            "type": "flow"
        }
        
        #self.out2 = postGmsRestSession(GmsRestURL.GMS_REALTIMESTATS_NEPK % nenum, NATcp)
        self.out2 = postGmsRestSession(GmsRestURL.GMS_REALTIMESTATS % nenum, NATcp)
        return self.out2


 
    def postReatTimeState_TCP_NOT_Accelerated_Flow(self,nenum):
        if nenum == "self.A_NE":
            x = 0
        elif nenum == "self.B_NE":
            x = 1
        else:
            x = 2    
    
        NATcp = {
            "filter": "3",
            "name": "1",
            "type": "flow"
        }
        
        #self.out2 = postGmsRestSession(GmsRestURL.GMS_REALTIMESTATS_NEPK % nenum, NATcp)
        self.out2 = postGmsRestSession(GmsRestURL.GMS_REALTIMESTATS % nenum, NATcp)
        return self.out2





    def tearDown(self):
        self.spsessions[0].close()
        self.spsessions[1].close()
        self.spsessions[2].close()



