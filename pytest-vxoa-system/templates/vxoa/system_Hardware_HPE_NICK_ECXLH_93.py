import lab_credentials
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
import requests
from api.common.gms_dependency import *
from collections import defaultdict
#from testsuites.system.common.system_helpers import FlowsHelpers
from testsuites.system.common.system_helpers import ChangeApplianceModeHelpers
#from api.cli.flowscli import FlowsCli
#import requests



#os.environ['PYTHONPATH']='/home/jenkins/Spirent/Spirent_TestCenter_5.19/Spirent_TestCenter_Application_Linux/API/Python:/home/jenkins/workspace/cindy_test/tools:/home/jenkins/workspace/cindy_test/selenium/tools/:/home/jenkins/workspace/cindy_test/sdwan_vm_deploy/utilities/'
#from StcPython import StcPython

class SystemHardwareHPE_NICK_ECXLH_93_Temp(FlowsHelpers, unittest.TestCase):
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
        
        self.step.genInfo(" ====================== drive data ======================= ")
        self.sp_names = []
        
        self.sp_names = self.drive_data["appliance_name"]
        self.step.genInfo("sp_names = %s" % self.sp_names)
        self.applianceName = self.drive_data["appliance_name"][0]
        self.step.genInfo("applianceName = %s" % self.applianceName)
        self.mgmt0 = "%s" % self.drive_data["appliance_mgmt0_ip"][0]   
        self.step.genInfo("mgmt0 ip = %s" % self.mgmt0)
        self.mgmt0_nexthop = "%s" % self.drive_data["appliance_mgmt0_nexthop_ip"][0]
        self.step.genInfo("mgmt0 nexthop ip = %s" % self.mgmt0_nexthop)
        self.mgmt1 = "%s" % self.drive_data["appliance_mgmt1_ip"][0]
        self.step.genInfo("mgmt1 ip = %s" % self.mgmt1)
        self.mgmt1_nexthop = "%s" % self.drive_data["appliance_mgmt1_nexthop_ip"][0]
        self.step.genInfo("mgmt1 nexthop ip = %s" % self.mgmt1_nexthop)
        self.mgmt1_mask = "%s" % self.drive_data["appliance_mgmt1_mask"][0]
        self.step.genInfo("mgmt1 mask = %s" % self.mgmt1_mask)
        #self.app_neid = "%s" % self.drive_data["appliance_NEID"][0]
        #self.step.genInfo("app_neid = %s" % self.app_neid)
        self.hostname = "%s" % self.drive_data["Hostname"][0]  
        self.step.genInfo("hostname = %s" % self.hostname)
        self.mgmt1_neighbor = "%s" % self.drive_data["mgmt1_neighbor"][0]
        self.step.genInfo("mgmt1_neighbor = %s" % self.mgmt1_neighbor)

        self.rj45 = self.drive_data["RJ45"]
        self.step.genInfo(" RJ45 = %s" % self.rj45)

        self.Bonding_multi_wan_ports = "%s" % self.drive_data["Bonding_multi_wan_ports"]
        self.step.genInfo("Bonding_multi_wan_ports = %s" % self.Bonding_multi_wan_ports)
        self.Bonding_multi_lan_ports = "%s" % self.drive_data["Bonding_multi_lan_ports"]
        self.step.genInfo("Bonding_multi_lan_ports = %s" % self.Bonding_multi_lan_ports)
        
        self.transceiver_interface_speed = self.drive_data["transceiver_interface_speed"]
        self.tran_interf_speed_dic1 = {}
        self.tran_interf_speed_long = len(self.transceiver_interface_speed)
        if self.tran_interf_speed_long > 1:
            for b in range(0,self.tran_interf_speed_long,2):
               c = b
               c = c+1
               self.tran_interf_speed_dic1.update({'%s' % self.transceiver_interface_speed[b]:self.transceiver_interface_speed[c]})
               self.step.genInfo(self.tran_interf_speed_dic1) 
            self.step.genInfo(" ******************** tran_interf_speed_dic1 ************************ ")
            self.step.genInfo(json.dumps(self.tran_interf_speed_dic1,indent=4))   
        
        self.PDU_appliance_name_1 = self.drive_data["PDU_appliance_name_1"]
        self.step.genInfo(" PDU_appliance_name_1 = %s" % self.PDU_appliance_name_1)
        self.PDU_appliance_name_1_plugnumber = self.drive_data["PDU_appliance_name_1"][0]
        self.step.genInfo(" PDU_appliance_name_1_plugnumber = %s" % self.PDU_appliance_name_1_plugnumber)
        
        self.PDU_appliance_name_2 = self.drive_data["PDU_appliance_name_2"]
        self.step.genInfo(" PDU_appliance_name_2 = %s" % self.PDU_appliance_name_2)
        if len(self.PDU_appliance_name_2) > 1: 
            self.PDU_appliance_name_2_plugnumber = self.drive_data["PDU_appliance_name_2"][0]
            self.step.genInfo(" PDU_appliance_name_2_plugnumber = %s" % self.PDU_appliance_name_2_plugnumber)
        
        
        
        self.No_mgmt1_appliances = self.drive_data["No_mgmt1_appliances"]
        self.step.genInfo(" No_mgmt1_appliances = %s" % self.No_mgmt1_appliances)
        self.step.genInfo(" applianceName = %s" % self.applianceName)
        if self.applianceName in self.No_mgmt1_appliances:
            self.no_mgmt1 = "yes"
        else:
            self.no_mgmt1 = "no"
        self.step.genInfo("no_mgmt1 = %s" % self.no_mgmt1)
        
        self.No_factory_reset = self.drive_data["No_factory_reset"]
        self.step.genInfo(" No_factory_reset = %s" % self.No_factory_reset)
        if self.applianceName in self.No_factory_reset:
            self.no_FactoryReset = "yes"
        else:
            self.no_FactoryReset = "no"
        self.step.genInfo("no_FactoryReset = %s" % self.no_FactoryReset)
        
        self.wan_can_change_speed = self.drive_data["wan_can_change_speed"]
        self.step.genInfo(" wan_can_change_speed = %s" % self.wan_can_change_speed)
        
       
        self.fiber_tlan = self.drive_data["fiber_tlan"]
        self.step.genInfo(" fiber_tlan = %s" % self.fiber_tlan)
        self.fiber_tlan_dic1 = {}
        self.fiber_tlan_long = len(self.fiber_tlan)
        if self.fiber_tlan_long > 1:
           for b in range(0,self.fiber_tlan_long,2):
               c = b
               c = c+1
               self.fiber_tlan_dic1.update({'%s' % self.fiber_tlan[b]:self.fiber_tlan[c]})
               self.step.genInfo(self.fiber_tlan_dic1)

        self.fiber_twan = self.drive_data["fiber_twan"]
        self.step.genInfo(" fiber_twan = %s" % self.fiber_twan)
        self.fiber_twan_dic1 = {}
        self.fiber_twan_long = len(self.fiber_twan)
        if self.fiber_twan_long > 1:
           for b in range(0,self.fiber_twan_long,2):
               c = b
               c = c+1
               self.fiber_twan_dic1.update({'%s' % self.fiber_twan[b]:self.fiber_twan[c]})
               self.step.genInfo(self.fiber_twan_dic1)               
       
        self.lan_labels = self.drive_data["lan_labels"]
       
       
       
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
        
        self.wan_switch4 = self.drive_data["wan_switch4"]        
        self.step.genInfo("wan_switch4 = %s" % self.wan_switch4)
        self.lan_switch4 = self.drive_data["lan_switch4"]        
        self.step.genInfo("lan_switch4 = %s" % self.lan_switch4)        
        
        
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
        self.use_Aruba8325_Fiber_Wan = self.drive_data["use_Aruba8325_Fiber_Wan"][0]        
        self.step.genInfo("use_Aruba8325_Fiber_Wan = %s" % self.use_Aruba8325_Fiber_Wan)     
        self.use_Aruba8325_Fiber_Lan = self.drive_data["use_Aruba8325_Fiber_Lan"][0]        
        self.step.genInfo("use_Aruba8325_Fiber_Lan = %s" % self.use_Aruba8325_Fiber_Lan)         
        
        
        
        
        
        
        self.TWAN_transceiver = self.drive_data["TWAN_transceiver"]
        self.TWAN_transceiver_long = len(self.TWAN_transceiver)
        self.TWAN_transceiver_dic1 = {}
        if self.TWAN_transceiver_long > 1:
            for a in range(0,self.TWAN_transceiver_long,8):
                b = a
                c = a
                b = b+1
                c = c+8
                self.TWAN_transceiver_dic1.update({'%s' % self.TWAN_transceiver[a] : self.TWAN_transceiver[b:c]})
            self.step.genInfo(" ******************** TWAN_transceiver_dic1 ************************ ")
            self.step.genInfo(json.dumps(self.TWAN_transceiver_dic1,indent=4))
            
           
           
        self.TLAN_transceiver = self.drive_data["TLAN_transceiver"]
        self.TLAN_transceiver_long = len(self.TLAN_transceiver)
        self.TLAN_transceiver_dic1 = {}
        if self.TLAN_transceiver_long > 1:
            for a in range(0,self.TLAN_transceiver_long,8):
                b = a
                c = a
                b = b+1
                c = c+8
                self.TLAN_transceiver_dic1.update({'%s' % self.TLAN_transceiver[a] : self.TLAN_transceiver[b:c]})
            self.step.genInfo(" ******************** TLAN_transceiver_dic1 ************************ ")
            self.step.genInfo(json.dumps(self.TLAN_transceiver_dic1,indent=4))

            
        
        self.nexus_ip_list = self.drive_data["nexus_ip_list"]
        self.nexus_ip_list_long = len(self.nexus_ip_list)
        self.nexus_ip_list_dic1 = {}
        if self.nexus_ip_list_long > 1:
            for a in range(0,self.nexus_ip_list_long,2):
                b = a
                b = b+1
                self.nexus_ip_list_dic1.update({'%s' % self.nexus_ip_list[a] : self.nexus_ip_list[b]})
            self.step.genInfo(" ******************** nexus_ip_list_dic1 ************************ ")    
            self.step.genInfo(json.dumps(self.nexus_ip_list_dic1,indent=4)) 
            
                            
            
        self.arista_ip_list = self.drive_data["arista_ip_list"]
        self.arista_ip_list_long = len(self.arista_ip_list)
        self.arista_ip_list_dic1 = {}
        if self.arista_ip_list_long > 1:
            for a in range(0,self.arista_ip_list_long,2):
                b = a
                b = b+1
                self.arista_ip_list_dic1.update({'%s' % self.arista_ip_list[a] : self.arista_ip_list[b]})
            self.step.genInfo(" ******************** arista_ip_list_dic1 ************************ ")    
            self.step.genInfo(json.dumps(self.arista_ip_list_dic1,indent=4))         
        
        
        
        self.cisco3850_4_ip_list = self.drive_data["cisco3850_4_ip_list"]
        self.cisco3850_4_ip_list_long = len(self.cisco3850_4_ip_list)
        self.cisco3850_4_ip_list_dic1 = {}
        if self.cisco3850_4_ip_list_long > 1:
            for a in range(0,self.cisco3850_4_ip_list_long,2):
                b = a
                b = b+1
                self.cisco3850_4_ip_list_dic1.update({'%s' % self.cisco3850_4_ip_list[a] : self.cisco3850_4_ip_list[b]})
            self.step.genInfo(" ******************** cisco3850_4_ip_list_dic1 ************************ ")    
            self.step.genInfo(json.dumps(self.cisco3850_4_ip_list_dic1,indent=4))         
        
        
        
        
        self.cisco3850P_ip_list = self.drive_data["cisco3850P_ip_list"]
        self.cisco3850P_ip_list_long = len(self.cisco3850P_ip_list)
        self.cisco3850P_ip_list_dic1 = {}
        if self.cisco3850P_ip_list_long > 1:
            for a in range(0,self.cisco3850P_ip_list_long,2):
                b = a
                b = b+1
                self.cisco3850P_ip_list_dic1.update({'%s' % self.cisco3850P_ip_list[a] : self.cisco3850P_ip_list[b]})
            self.step.genInfo(" ******************** cisco3850P_ip_list_dic1 ************************ ")    
            self.step.genInfo(json.dumps(self.cisco3850P_ip_list_dic1,indent=4))  


        self.cisco3850_4_ip_list = self.drive_data["cisco3850_4_ip_list"]
        self.cisco3850_4_ip_list_long = len(self.cisco3850_4_ip_list)
        self.cisco3850_4_ip_list_dic1 = {}
        if self.cisco3850_4_ip_list_long > 1:
            for a in range(0,self.cisco3850_4_ip_list_long,2):
                b = a
                b = b+1
                self.cisco3850_4_ip_list_dic1.update({'%s' % self.cisco3850_4_ip_list[a] : self.cisco3850_4_ip_list[b]})
            self.step.genInfo(" ******************** cisco3850_4_ip_list_dic1 ************************ ")    
            self.step.genInfo(json.dumps(self.cisco3850_4_ip_list_dic1,indent=4)) 

            
            
        self.cisco3850_5_ip_list = self.drive_data["cisco3850_5_ip_list"]
        self.cisco3850_5_ip_list_long = len(self.cisco3850_5_ip_list)
        self.cisco3850_5_ip_list_dic1 = {}
        if self.cisco3850_5_ip_list_long > 1:
            for a in range(0,self.cisco3850_5_ip_list_long,2):
                b = a
                b = b+1
                self.cisco3850_5_ip_list_dic1.update({'%s' % self.cisco3850_5_ip_list[a] : self.cisco3850_5_ip_list[b]})
            self.step.genInfo(" ******************** cisco3850_5_ip_list_dic1 ************************ ")    
            self.step.genInfo(json.dumps(self.cisco3850_5_ip_list_dic1,indent=4))         
        
        
        self.tgA_1_Name = self.drive_data["tgA_1_Name"][0]
        self.step.genInfo("tgA_1_Name = %s" % self.tgA_1_Name)
        self.tgB_1_Name = self.drive_data["tgB_1_Name"][0]
        self.step.genInfo("tgB_1_Name = %s" % self.tgB_1_Name)
        #self.twan0 = self.drive_data["appliance_twan0"]
        #self.step.genInfo("twan0 = %s" % self.twan0)
        #self.twan1 = self.drive_data["appliance_twan1"]
        #self.step.genInfo("twan1 = %s" % self.twan1)
        #self.twan2 = self.drive_data["appliance_twan2"]
        #self.step.genInfo("twan2 = %s" % self.twan2)
        #self.twan3 = self.drive_data["appliance_twan3"]
        #self.step.genInfo("twan3 = %s" % self.twan3)
        #self.twan4 = self.drive_data["appliance_twan4"]
        #self.step.genInfo("twan4 = %s" % self.twan4)
        
        self.twan_number = self.drive_data["twan_number"][0]
        self.step.genInfo("twan_number = %s" % self.twan_number)
        self.twan_number_mac = self.drive_data["twan_number_mac"]
        self.step.genInfo("twan_number_mac = %s" % self.twan_number_mac)
        self.tlan_number = self.drive_data["tlan_number"][0]
        self.tlan_number_mac = self.drive_data["tlan_number_mac"]
        self.wan_number = self.drive_data["wan_number"][0]
        self.wan_number_mac = self.drive_data["wan_number_mac"]
        self.lan_number = self.drive_data["lan_number"][0]
        self.lan_number_mac = self.drive_data["lan_number_mac"]
              
        
        self.twan_mac_dic1 = {}
        self.twan_number_1 = len(self.twan_number_mac)
        self.step.genInfo("twan_number_1 = %s" % self.twan_number_1)
        if self.twan_number_1 > 1:
            for x in range(0,self.twan_number_1,2):
                x1 = x
                self.twan_mac_dic1.update({"%s" % self.twan_number_mac[x]: self.twan_number_mac[(x1+1)]}) 
            self.step.genInfo("twan_mac_dic1 = %s" % self.twan_mac_dic1)          
        
        
        
        self.tlan_mac_dic1 = {}
        self.tlan_number_1 = len(self.tlan_number_mac)
        self.step.genInfo("tlan_number_1 = %s" % self.tlan_number_1)
        if self.tlan_number_1 > 1:
            for x in range(0,self.tlan_number_1,2):
                x1 = x
                self.tlan_mac_dic1.update({"%s" % self.tlan_number_mac[x]: self.tlan_number_mac[(x1+1)]}) 
            self.step.genInfo("tlan_mac_dic1 = %s" % self.tlan_mac_dic1)
        
        
        
        self.wan_mac_dic1 = {}
        self.wan_number_1 = len(self.wan_number_mac)
        if self.wan_number_1 > 1:
            for x in range(0,self.wan_number_1,2):
                x1 = x
                self.wan_mac_dic1.update({"%s" % self.wan_number_mac[x]: self.wan_number_mac[(x1+1)]}) 
            self.step.genInfo("wan_mac_dic1 = %s" % self.wan_mac_dic1)          
        
        
        
        self.lan_mac_dic1 = {}
        self.lan_number_1 = len(self.lan_number_mac)
        if self.lan_number_1 > 1:
            for x in range(0,self.lan_number_1,2):
                x1 = x
                self.lan_mac_dic1.update({"%s" % self.lan_number_mac[x]: self.lan_number_mac[(x1+1)]}) 
            self.step.genInfo("lan_mac_dic1 = %s" % self.lan_mac_dic1)        
        
        
    
        
        #self.dut_tunnel_wan = self.drive_data["appliance_twan0"][0]
        #self.step.genInfo(" dut_tunnel_wan = %s" % self.dut_tunnel_wan)
        
        #self.tlan0 = self.drive_data["appliance_tlan0"]
        #self.step.genInfo("tlan0 = %s" % self.tlan0)
        #self.tlan1 = self.drive_data["appliance_tlan1"]
        #self.step.genInfo("tlan1 = %s" % self.tlan1)
        #self.tlan2 = self.drive_data["appliance_tlan2"]
        #self.step.genInfo("tlan2 = %s" % self.tlan2)
        #self.tlan3 = self.drive_data["appliance_tlan3"]
        #self.step.genInfo("tlan3 = %s" % self.tlan3)
        #self.tlan4 = self.drive_data["appliance_tlan4"]
        #self.step.genInfo("tlan4 = %s" % self.tlan4)
        
        
        #self.wan0 = self.drive_data["appliance_wan0"]
        #self.step.genInfo("wan0 = %s" % self.wan0)
        #self.wan1 = self.drive_data["appliance_wan1"]
        #self.step.genInfo("wan1 = %s" % self.wan1)
        #self.wan2 = self.drive_data["appliance_wan2"]
        #self.step.genInfo("wan2 = %s" % self.wan2)        
        #self.wan3 = self.drive_data["appliance_wan3"]
        #self.step.genInfo("wan3 = %s" % self.wan3)
        #self.wan4 = self.drive_data["appliance_wan4"]
        #self.step.genInfo("wan4 = %s" % self.wan4)
        
        
        
        
        #self.lan0 = self.drive_data["appliance_lan0"]
        #self.step.genInfo("lan0 = %s" % self.lan0)
        #self.lan1 = self.drive_data["appliance_lan1"]
        #self.step.genInfo("lan1 = %s" % self.lan1)
        #self.lan2 = self.drive_data["appliance_lan2"]
        #self.step.genInfo("lan2 = %s" % self.lan2)
        #self.lan3 = self.drive_data["appliance_lan3"]
        #self.step.genInfo("lan3 = %s" % self.lan3)
        #self.lan4 = self.drive_data["appliance_lan4"]
        #self.step.genInfo("lan4 = %s" % self.lan4)
        
        
        
        self.mgmt0All = self.drive_data["appliance_mgmt0"]
        self.step.genInfo("mgmt0All = %s" % self.mgmt0All)
        self.mgmt1All = self.drive_data["appliance_mgmt1"]
        self.step.genInfo("mgmt1All = %s" % self.mgmt1All)
        
        self.mgmt0_mac_dic1 = {}
        self.mgmt0All_1 = int(len(self.mgmt0All))
        self.step.genInfo("mgmt0All_1 = %s" % self.mgmt0All_1)
        for a in range(0,self.mgmt0All_1,2):
            a1 = a+2
            if a1 <= self.mgmt0All_1:
                self.step.genInfo(self.mgmt0All[a])
                self.step.genInfo(self.mgmt0All[a1])
                self.mgmt0_mac_dic1.update({"%s" % self.mgmt0All[a]:self.mgmt0All[a1]})
        self.step.genInfo("mgmt0_mac_dic1 = %s" % self.mgmt0_mac_dic1)
            
        self.mgmt1_mac_dic1 = {}
        self.mgmt1All_1 = int(len(self.mgmt1All))
        if self.mgmt1All_1 > 0:
            for a in range(0,self.mgmt1All_1,2):
                a1 = a+2
                if a1 <= self.mgmt1All_1:
                    self.mgmt1_mac_dic1.update({"%s" % self.mgmt1All[a]:self.mgmt1All[a1]})  
            self.step.genInfo("mgmt1_mac_dic1 = %s" % self.mgmt1_mac_dic1)

            
        self.mgmt0_ip_dic1 = {}
        self.mgmt0All_1 = int(len(self.mgmt0All))
        for a in range(0,self.mgmt0All_1,2):
            a1 = a+1
            if a1 < self.mgmt0All_1:
                self.mgmt0_ip_dic1.update({"%s" % self.mgmt0All[a]:self.mgmt0All[a1]})
        self.step.genInfo("mgmt0_ip_dic1 = %s" % self.mgmt0_ip_dic1)
            
            
        self.mgmt1_ip_dic1 = {}
        self.mgmt1All_1 = int(len(self.mgmt1All))
        if self.mgmt1All_1 > 0:    
            for a in range(0,self.mgmt1All_1,2):
                a1 = a+2
                if a1 < self.mgmt1All_1:
                    self.mgmt1_ip_dic1.update({"%s" % self.mgmt1All[a]:self.mgmt1All[a1]})  
            self.step.genInfo("mgmt1_ip_dic1 = %s" % self.mgmt1_ip_dic1)    
            
            
            
        
        #self.twan0_transceiver = self.drive_data["twan0_transceiver"]
        #self.step.genInfo("twan0_transceiver = %s" % self.twan0_transceiver)
        #self.twan1_transceiver = self.drive_data["twan1_transceiver"]
        #self.step.genInfo("twan1_transceiver = %s" % self.twan1_transceiver)
        #self.twan2_transceiver = self.drive_data["twan2_transceiver"]
        #self.step.genInfo("twan2_transceiver = %s" % self.twan2_transceiver)
        #self.tlan0_transceiver = self.drive_data["tlan0_transceiver"]
        #self.step.genInfo("tlan0_transceiver = %s" % self.tlan0_transceiver)
        #self.tlan1_transceiver = self.drive_data["tlan1_transceiver"]
        #self.step.genInfo("tlan1_transceiver = %s" % self.tlan1_transceiver)
        #self.tlan2_transceiver = self.drive_data["tlan2_transceiver"]
        #self.step.genInfo("tlan2_transceiver = %s" % self.tlan2_transceiver)
        
        self.nexus_mac = self.drive_data["cisco-nexus-9000_mac"]
        self.step.genInfo("nexus_mac = %s" % self.nexus_mac)
        self.arista_mac = self.drive_data["arista-dcx7820_mac"]
        self.step.genInfo("arista_mac = %s" % self.arista_mac)
        self.cisco3850P_mac = self.drive_data["cisco-3850P_mac"]
        self.step.genInfo("cisco3850P_mac = %s" % self.cisco3850P_mac)
        self.cisco3850N_mac = self.drive_data["cisco-3850N_mac"]
        self.step.genInfo("cisco3850N_mac = %s" % self.cisco3850N_mac) 
        self.cisco3850_4_mac = self.drive_data["cisco-3850-4_mac"]
        self.step.genInfo("cisco3850_4_mac = %s" % self.cisco3850_4_mac)
        self.cisco3850_5_mac = self.drive_data["cisco-3850-5_mac"]
        self.step.genInfo("cisco3850_5_mac = %s" % self.cisco3850_5_mac) 
        
        self.Aruba8325_Fiber_Wan_mac = self.drive_data["Aruba8325_Fiber_Wan_mac"]
        self.step.genInfo("Aruba8325_Fiber_Wan_mac = %s" % self.Aruba8325_Fiber_Wan_mac)
        self.Aruba8325_Fiber_Lan_mac = self.drive_data["Aruba8325_Fiber_Lan_mac"]
        self.step.genInfo("Aruba8325_Fiber_Lan_mac = %s" % self.Aruba8325_Fiber_Lan_mac)        
        
        
        self.Aruba8325_Fiber_Wan_vlan = self.drive_data["Aruba8325_Fiber_Wan_vlan"]
        self.step.genInfo("Aruba8325_Fiber_Wan_vlan = %s" % self.Aruba8325_Fiber_Wan_vlan)   
        self.Aruba8325_Fiber_Lan_vlan = self.drive_data["Aruba8325_Fiber_Lan_vlan"]
        self.step.genInfo("Aruba8325_Fiber_Lan_vlan = %s" % self.Aruba8325_Fiber_Lan_vlan) 
        self.Aruba8325_Fiber_Wan_vlan_config = self.drive_data["Aruba8325_Fiber_Wan_vlan_config"]
        self.step.genInfo("Aruba8325_Fiber_Wan_vlan_config = %s" % self.Aruba8325_Fiber_Wan_vlan_config)   
        self.Aruba8325_Fiber_Lan_vlan_config = self.drive_data["Aruba8325_Fiber_Lan_vlan_config"]
        self.step.genInfo("Aruba8325_Fiber_Lan_vlan_config = %s" % self.Aruba8325_Fiber_Lan_vlan_config)       
        
        
        
        
        self.Aruba8325_Fiber_Wan_vlan_long = len(self.Aruba8325_Fiber_Wan_vlan)
        self.step.genInfo(self.Aruba8325_Fiber_Wan_vlan_long)
        if len(self.Aruba8325_Fiber_Wan_vlan) > 1:
            self.Aruba8325_Fiber_Wan_vlan_dic1 = {}
            for a1 in range(0,self.Aruba8325_Fiber_Wan_vlan_long,3):
                x1 = a1+1
                x2 = x1+2
                self.Aruba8325_Fiber_Wan_vlan_dic1.update({'%s' % self.Aruba8325_Fiber_Wan_vlan[a1]:self.Aruba8325_Fiber_Wan_vlan[x1:x2]})   
            self.step.genInfo("Aruba8325_Fiber_Wan_vlan_dic1 = %s" % self.Aruba8325_Fiber_Wan_vlan_dic1)
            
            
        self.Aruba8325_Fiber_Lan_vlan_long = len(self.Aruba8325_Fiber_Lan_vlan)
        self.step.genInfo(self.Aruba8325_Fiber_Lan_vlan_long)
        if len(self.Aruba8325_Fiber_Lan_vlan) > 1:
            self.Aruba8325_Fiber_Lan_vlan_dic1 = {}
            for a1 in range(0,self.Aruba8325_Fiber_Lan_vlan_long,3):
                x1 = a1+1
                x2 = x1+2
                self.Aruba8325_Fiber_Lan_vlan_dic1.update({'%s' % self.Aruba8325_Fiber_Lan_vlan[a1]:self.Aruba8325_Fiber_Lan_vlan[x1:x2]})   
            self.step.genInfo("Aruba8325_Fiber_Lan_vlan_dic1 = %s" % self.Aruba8325_Fiber_Lan_vlan_dic1)            
            
        
        self.Aruba8325_Fiber_Wan_vlan_config_long = len(self.Aruba8325_Fiber_Wan_vlan_config)
        self.step.genInfo(self.Aruba8325_Fiber_Wan_vlan_config_long)
        if len(self.Aruba8325_Fiber_Wan_vlan_config) > 1:
            self.Aruba8325_Fiber_Wan_vlan_config_dic1 = {}
            for a1 in range(0,self.Aruba8325_Fiber_Wan_vlan_config_long,4):
                x1 = a1+1
                x2 = x1+3
                self.Aruba8325_Fiber_Wan_vlan_config_dic1.update({'%s' % self.Aruba8325_Fiber_Wan_vlan_config[a1]:self.Aruba8325_Fiber_Wan_vlan_config[x1:x2]})   
            self.step.genInfo("Aruba8325_Fiber_Wan_vlan_config_dic1 = %s" % self.Aruba8325_Fiber_Wan_vlan_config_dic1)        
        
        
        self.Aruba8325_Fiber_Lan_vlan_config_long = len(self.Aruba8325_Fiber_Lan_vlan_config)
        self.step.genInfo(self.Aruba8325_Fiber_Lan_vlan_config_long)
        if len(self.Aruba8325_Fiber_Lan_vlan_config) > 1:
            self.Aruba8325_Fiber_Lan_vlan_config_dic1 = {}
            for a1 in range(0,self.Aruba8325_Fiber_Lan_vlan_config_long,4):
                x1 = a1+1
                x2 = x1+3
                self.Aruba8325_Fiber_Lan_vlan_config_dic1.update({'%s' % self.Aruba8325_Fiber_Lan_vlan_config[a1]:self.Aruba8325_Fiber_Lan_vlan_config[x1:x2]})   
            self.step.genInfo("Aruba8325_Fiber_Lan_vlan_config_dic1 = %s" % self.Aruba8325_Fiber_Lan_vlan_config_dic1)    
       
        self.Aruba8325_Fiber_Wan_vlan_mac = self.drive_data["Aruba8325_Fiber_Wan_vlan_mac"]
        self.Aruba8325_Fiber_Wan_vlan_mac_long = len(self.Aruba8325_Fiber_Wan_vlan_mac)
        self.step.genInfo(self.Aruba8325_Fiber_Wan_vlan_mac_long)
        if self.Aruba8325_Fiber_Wan_vlan_mac_long > 1:
            self.Aruba8325_Fiber_Wan_vlan_mac_dic1 = {}
            for a1 in range(0,self.Aruba8325_Fiber_Wan_vlan_mac_long,4):
                x1 = a1+1
                x2 = x1+3
                self.Aruba8325_Fiber_Wan_vlan_mac_dic1.update({'%s' % self.Aruba8325_Fiber_Wan_vlan_mac[a1]:self.Aruba8325_Fiber_Wan_vlan_mac[x1:x2]})   
            self.step.genInfo("Aruba8325_Fiber_Wan_vlan_mac_dic1 = %s" % self.Aruba8325_Fiber_Wan_vlan_mac_dic1)    
               
        
        self.Aruba8325_Fiber_Lan_vlan_mac = self.drive_data["Aruba8325_Fiber_Lan_vlan_mac"]
        self.Aruba8325_Fiber_Lan_vlan_mac_long = len(self.Aruba8325_Fiber_Lan_vlan_mac)
        self.step.genInfo(self.Aruba8325_Fiber_Lan_vlan_mac_long)
        if self.Aruba8325_Fiber_Lan_vlan_mac_long > 1:
            self.Aruba8325_Fiber_Lan_vlan_mac_dic1 = {}
            for a1 in range(0,self.Aruba8325_Fiber_Lan_vlan_mac_long,4):
                x1 = a1+1
                x2 = x1+3
                self.Aruba8325_Fiber_Lan_vlan_mac_dic1.update({'%s' % self.Aruba8325_Fiber_Lan_vlan_mac[a1]:self.Aruba8325_Fiber_Lan_vlan_mac[x1:x2]})   
            self.step.genInfo("Aruba8325_Fiber_Lan_vlan_mac_dic1 = %s" % self.Aruba8325_Fiber_Lan_vlan_mac_dic1)        
        
        
        
        
        self.nexus_mac_dic1 = {}
        self.nexus_mac_long = len(self.nexus_mac)
        if self.nexus_mac_long > 1:
            for a1 in range(0,self.nexus_mac_long,2):
                self.nexus_mac_dic1.update({'%s' % self.nexus_mac[a1]:self.nexus_mac[(a1+1)]})
            self.step.genInfo("nexus_mac_dic1 = %s" % self.nexus_mac_dic1)
        
        
        self.arista_mac_dic1 = {}
        self.arista_mac_long = len(self.arista_mac)
        if self.arista_mac_long > 1:
            for a1 in range(0,self.arista_mac_long,2):
                self.arista_mac_dic1.update({'%s' % self.arista_mac[a1]:self.arista_mac[(a1+1)]})
            self.step.genInfo("arista_mac_dic1 = %s" % self.arista_mac_dic1)        
        
        
        self.cisco3850P_mac_dic1 = {}
        self.cisco3850P_mac_long = len(self.cisco3850P_mac)
        if self.cisco3850P_mac_long > 1:
            for a1 in range(0,self.cisco3850P_mac_long,2):
                self.cisco3850P_mac_dic1.update({'%s' % self.cisco3850P_mac[a1]:self.cisco3850P_mac[(a1+1)]})
            self.step.genInfo("cisco3850P_mac_dic1 = %s" % self.cisco3850P_mac_dic1)                
        
        
        self.cisco3850N_mac_dic1 = {}
        self.cisco3850N_mac_long = len(self.cisco3850N_mac)
        if self.cisco3850N_mac_long > 1:
            for a1 in range(0,self.cisco3850N_mac_long,2):
                self.cisco3850N_mac_dic1.update({'%s' % self.cisco3850N_mac[a1]:self.cisco3850N_mac[(a1+1)]})
            self.step.genInfo("cisco3850N_mac_dic1 = %s" % self.cisco3850N_mac_dic1)        
        
        
        self.cisco3850_4_mac_dic1 = {}
        self.cisco3850_4_mac_long = len(self.cisco3850_4_mac)
        if self.cisco3850_4_mac_long > 1:
            for a1 in range(0,self.cisco3850_4_mac_long,2):
                self.cisco3850_4_mac_dic1.update({'%s' % self.cisco3850_4_mac[a1]:self.cisco3850_4_mac[(a1+1)]})
            self.step.genInfo("cisco3850_4_mac_dic1 = %s" % self.cisco3850_4_mac_dic1)    


        self.cisco3850_5_mac_dic1 = {}
        self.cisco3850_5_mac_long = len(self.cisco3850_5_mac)
        if self.cisco3850_5_mac_long > 1:
            for a1 in range(0,self.cisco3850_5_mac_long,2):
                self.cisco3850_5_mac_dic1.update({'%s' % self.cisco3850_5_mac[a1]:self.cisco3850_5_mac[(a1+1)]})
            self.step.genInfo("cisco3850_5_mac_dic1 = %s" % self.cisco3850_5_mac_dic1)                
        
      
        self.Aruba8325_Fiber_Wan_mac_dic1 = {}
        self.Aruba8325_Fiber_Wan_mac_long = len(self.Aruba8325_Fiber_Wan_mac)
        if self.Aruba8325_Fiber_Wan_mac_long > 1:
            for a1 in range(0,self.Aruba8325_Fiber_Wan_mac_long,2):
                self.Aruba8325_Fiber_Wan_mac_dic1.update({'%s' % self.Aruba8325_Fiber_Wan_mac[a1]:self.Aruba8325_Fiber_Wan_mac[(a1+1)]})
            self.step.genInfo("Aruba8325_Fiber_Wan_mac_dic1 = %s" % self.Aruba8325_Fiber_Wan_mac_dic1)  


        self.Aruba8325_Fiber_Lan_mac_dic1 = {}
        self.Aruba8325_Fiber_Lan_mac_long = len(self.Aruba8325_Fiber_Lan_mac)
        if self.Aruba8325_Fiber_Lan_mac_long > 1:
            for a1 in range(0,self.Aruba8325_Fiber_Lan_mac_long,2):
                self.Aruba8325_Fiber_Lan_mac_dic1.update({'%s' % self.Aruba8325_Fiber_Lan_mac[a1]:self.Aruba8325_Fiber_Lan_mac[(a1+1)]})
            self.step.genInfo("Aruba8325_Fiber_Lan_mac_dic1 = %s" % self.Aruba8325_Fiber_Lan_mac_dic1)  










      
        
        
        self.appA = self.drive_data["appliance_name_A"][0]
        self.step.genInfo("appA = %s" % self.appA)
        self.appB = self.drive_data["appliance_name_B"][0]
        self.step.genInfo("appB = %s" % self.appB)
        #self.sp_names.append(self.appA)
        #self.sp_names.append(self.appB)       
        self.step.genInfo("sp_names = %s" % self.sp_names)
        
        self.appB_interf = self.drive_data["appliance_name_B_tunnel_interface"][0] 
        self.step.genInfo("appliance_name_B_tunnel_interface , appB_interf = %s" % self.appB_interf)
        self.appB_rtr = self.drive_data["appliance_name_B_tunnel_interface"][1] 
        self.step.genInfo("appliance_name_B_tunnel_interface , appB_rtr = %s" % self.appB_rtr)
        self.appB_ip = self.drive_data["appliance_name_B_tunnel_interface"][2] 
        self.step.genInfo("appliance_name_B_tunnel_interface , appB_ip = %s" % self.appB_ip)
        self.appB_nhp= self.drive_data["appliance_name_B_tunnel_interface"][3] 
        self.step.genInfo("appliance_name_B_tunnel_interface , appB_nhp = %s" % self.appB_nhp)
        self.appB_subnet = self.drive_data["appliance_name_B_tunnel_interface"][4] 
        self.step.genInfo("appliance_name_B_tunnel_interface , appB_subnet = %s" % self.appB_subnet)
        self.rtrOther = self.appB_rtr
        self.ipOther = self.appB_ip 
        self.nhOther = self.appB_nhp
        
        
        self.Atg1_interface = self.drive_data["tg1_interface"]
        self.step.genInfo("Atg1_interface = %s" % self.Atg1_interface)
        self.tg1_interf = self.drive_data["tg1_interface"][0]
        self.step.genInfo("tg1_interf = %s" % self.tg1_interf)
        self.A_interface_with_tg = self.drive_data["appliance_name_A_tg"][0]
        self.step.genInfo("appliance_name_A_tg_interface_with_tg, A_interface_with_tg = %s" % self.A_interface_with_tg)

        self.Btg2_interface = self.drive_data["tg2_interface"]
        self.step.genInfo("Btg2_interface = %s" % self.Btg2_interface)
        self.tg2_interf = self.drive_data["tg2_interface"][0]
        self.step.genInfo("tg2_interf = %s" % self.tg2_interf)
        self.B_interface_with_tg = self.drive_data["appliance_name_B_tg"][0]
        self.step.genInfo("appliance_name_B_tg_interface_with_tg, B_interface_with_tg = %s" % self.B_interface_with_tg)
       
        
        self.wan_labels = self.drive_data["wan_labels"]
        self.wanlabelname = self.drive_data["wan_labels"][0]
        self.step.genInfo("wan labels = %s" % self.wan_labels)        
        
        self.appA_wan_ip = self.drive_data["appliance_name_A_wan_ip"][0]
        self.step.genInfo("appA_wan_ip = %s" % self.appA_wan_ip)       
        self.appA_wan_ip_24 = self.drive_data["appliance_name_A_wan_ip"][1]
        self.step.genInfo("appA_wan_ip_24 = %s" % self.appA_wan_ip_24)
        self.appB_wan_ip = self.drive_data["appliance_name_B_wan_ip"][0]
        self.step.genInfo("appB_wan_ip = %s" % self.appB_wan_ip)        
        self.appB_wan_ip_24 = self.drive_data["appliance_name_B_wan_ip"][1]
        self.step.genInfo("appB_wan_ip_24 = %s" % self.appB_wan_ip_24)
        
       
        self.tg1_interface = self.drive_data["tg1_interface"][0]
        self.step.genInfo("tg1_interface = %s" % self.tg1_interface)
        self.tg1_ipa = self.drive_data["tg1_interface"][1]
        self.step.genInfo("tg1_ipa = %s" % self.tg1_ipa)
        self.tg1_ipa_24_1 = self.drive_data["tg1_interface"][2]
        self.step.genInfo("tg1_ipa_24_1 = %s" % self.tg1_ipa_24_1)        
        self.tg1_ipa_24 = self.drive_data["tg1_interface"][2]
        self.step.genInfo("tg1_ipa_24 = %s" % self.tg1_ipa_24)
        self.tg1_ipa_24 = self.tg1_ipa_24+'/24'   
        self.step.genInfo(" tg1_ipa_24 = %s" % self.tg1_ipa_24)         
        self.tg1_nha = self.drive_data["tg1_interface"][3]
        self.step.genInfo("tg1_nha = %s" % self.tg1_nha)
        
        
        self.tg2_interface = self.drive_data["tg2_interface"][0]
        self.step.genInfo("tg2_interface = %s" % self.tg2_interface)
        self.tg2_ipa = self.drive_data["tg2_interface"][1]
        self.step.genInfo("tg2_ipa = %s" % self.tg2_ipa)
        self.tg2_ipa_24_1 = self.drive_data["tg2_interface"][2]   
        self.step.genInfo("tg2_ipa_24_1 = %s" % self.tg2_ipa_24_1)        
        self.tg2_ipa_24 = self.drive_data["tg2_interface"][2]   
        self.step.genInfo("tg2_ipa_24 = %s" % self.tg2_ipa_24) 
        self.tg2_ipa_24 = self.tg2_ipa_24+'/24'   
        self.step.genInfo(" tg2_ipa_24 = %s" % self.tg2_ipa_24)        
        self.tg2_nha = self.drive_data["tg2_interface"][3]
        self.step.genInfo("tg2_nha = %s" % self.tg2_nha)        
        
        self.tg2_interfOn_L3Switch = self.drive_data["tg2_inter_vlan_L3Switch"][0]
        self.step.genInfo("tg2_interfOn_L3Switch = %s" % self.tg2_interfOn_L3Switch)    
        self.tg2_VlanOn_L3Switch = self.drive_data["tg2_inter_vlan_L3Switch"][1]
        self.step.genInfo("tg2_VlanOn_L3Switch = %s" % self.tg2_VlanOn_L3Switch)  
        self.tg2_vlanNum_L3Switch = self.drive_data["tg2_inter_vlan_L3Switch"][2]
        self.step.genInfo("tg2_vlanNum_L3Switch = %s" % self.tg2_vlanNum_L3Switch)          
        
        
        self.cisco3850_4_port_origin_config = self.drive_data["cisco3850_4_port_origin_config"]
        self.cisco3850_4_port_origin_config_long = len(self.cisco3850_4_port_origin_config)
        self.cisco3850_4_port_origin_config_dic1 = {}
        if self.cisco3850_4_port_origin_config_long != 0:
            for a1 in range(0,self.cisco3850_4_port_origin_config_long,7):
                a100 = a1+1
                a200 = a1+7
                self.cisco3850_4_port_origin_config_dic1.update({"%s" % self.cisco3850_4_port_origin_config[a1]:self.cisco3850_4_port_origin_config[a100:a200]})
            self.step.genInfo(" cisco3850_4_port_origin_config_dic1 = %s" % self.cisco3850_4_port_origin_config_dic1)
                
 
        
        self.cisco3850_5_port_origin_config = self.drive_data["cisco3850_5_port_origin_config"]
        self.cisco3850_5_port_origin_config_long = len(self.cisco3850_5_port_origin_config)
        self.cisco3850_5_port_origin_config_dic1 = {}
        if self.cisco3850_5_port_origin_config_long != 0:
            for a1 in range(0,self.cisco3850_5_port_origin_config_long,7):
                a100 = a1+1
                a200 = a1+7
                self.cisco3850_5_port_origin_config_dic1.update({"%s" % self.cisco3850_5_port_origin_config[a1]:self.cisco3850_5_port_origin_config[a100:a200]})
            self.step.genInfo(" cisco3850_5_port_origin_config_dic1 = %s" % self.cisco3850_5_port_origin_config_dic1)
        
        
        self.cisco3850_5_tg_port_origin_config = self.drive_data["cisco3850_5_tg_port_origin_config"]
        self.step.genInfo(" cisco3850_5_tg_port_origin_config = %s" % self.cisco3850_5_tg_port_origin_config)
        
        self.rtrAll = self.drive_data["rtr_number"]
        self.rtr_number = self.drive_data["rtr_number"][0]
        self.rtr1 = self.drive_data["rtr_number"][1]
        self.rtr2 = self.drive_data["rtr_number"][2]
        self.rtr3 = self.drive_data["rtr_number"][3]
        self.rtr4 = self.drive_data["rtr_number"][4]
        
        self.wan_number =  self.drive_data["dut_wan_ip"][0]
        self.dut_wan_ip = self.drive_data["dut_wan_ip"]
        
        self.lan_number = self.drive_data["dut_lan_ip"][0]
        self.dut_lan_ip = self.drive_data["dut_lan_ip"]
        
        self.dut_twan_ip = self.drive_data["dut_twan_ip"]
        self.dut_twan_ip_dic1 = {}
        self.dut_twan_ip_long = len(self.dut_twan_ip)
        if self.dut_twan_ip_long > 1:
            for x in range(0,self.dut_twan_ip_long,2):
                y = x
                self.dut_twan_ip_dic1.update({'%s' % self.dut_twan_ip[x]:self.dut_twan_ip[(y+1)]})
            self.step.genInfo("dut_twan_ip_dic1 = %s" % self.dut_twan_ip_dic1)
        
        
        self.dut_tlan_ip = self.drive_data["dut_tlan_ip"]
        self.dut_tlan_ip_dic1 = {}
        self.dut_tlan_ip_long = len(self.dut_tlan_ip)
        if self.dut_tlan_ip_long > 1:
            for x in range(0,self.dut_tlan_ip_long,2):
                y = x
                self.dut_tlan_ip_dic1.update({'%s' % self.dut_tlan_ip[x]:self.dut_tlan_ip[(y+1)]})
            self.step.genInfo("dut_tlan_ip_dic1 = %s" % self.dut_tlan_ip_dic1)


        self.dut_justwan_ip = self.drive_data["dut_justwan_ip"]
        self.dut_justwan_ip_dic1 = {}
        self.dut_justwan_ip_long = len(self.dut_justwan_ip)
        if self.dut_justwan_ip_long > 1:
            for x in range(0,self.dut_justwan_ip_long,2):
                y = x
                self.dut_justwan_ip_dic1.update({'%s' % self.dut_justwan_ip[x]:self.dut_justwan_ip[(y+1)]})
            self.step.genInfo("dut_justwan_ip_dic1 = %s" % self.dut_justwan_ip_dic1)


        self.dut_justlan_ip = self.drive_data["dut_justlan_ip"]
        self.dut_justlan_ip_dic1 = {}
        self.dut_justlan_ip_long = len(self.dut_justlan_ip)
        if self.dut_justlan_ip_long > 1:
            for x in range(0,self.dut_justlan_ip_long,2):
                y = x
                self.dut_justlan_ip_dic1.update({'%s' % self.dut_justlan_ip[x]:self.dut_justlan_ip[(y+1)]})
            self.step.genInfo("dut_justlan_ip_dic1 = %s" % self.dut_justlan_ip_dic1)





        
        
        self.nexus_ip = self.drive_data["nexus_ip"]
        self.nexus_ip_long = len(self.nexus_ip)
        if self.nexus_ip_long > 1:
            self.nexus_twan0_ip = self.nexus_ip[1]
            self.nexus_twan0_ip_24 = self.nexus_twan0_ip+'/24'        
            self.step.genInfo(" nexus_twan0_ip = %s" % self.nexus_twan0_ip)
            self.step.genInfo(" nexus_twan0_ip_24 = %s" % self.nexus_twan0_ip_24)
            
            
        self.arista_ip = self.drive_data["arista_ip"]
        self.arista_ip_long = len(self.arista_ip)
        if self.arista_ip_long > 1:
            self.arista_tlan0_ip = self.arista_ip[1]
            self.arista_tlan0_ip_24 = self.arista_tlan0_ip+'/24'        
            self.step.genInfo(" arista_tlan0_ip = %s" % self.arista_tlan0_ip)
            self.step.genInfo(" arista_tlan0_ip_24 = %s" % self.arista_tlan0_ip_24)

        
        
        self.cisco3850_4_ip = self.drive_data["cisco3850_4_ip"]
        self.cisco3850_4_ip_long = len(self.cisco3850_4_ip)
        if self.cisco3850_4_ip_long > 1:
            self.cisco3850_4_wan0_ip = self.cisco3850_4_ip[1]
            self.cisco3850_4_wan0_ip_24 = self.cisco3850_4_wan0_ip+'/24'        
            self.step.genInfo(" cisco3850_4_wan0_ip = %s" % self.cisco3850_4_wan0_ip)
            self.step.genInfo(" cisco3850_4_wan0_ip_24 = %s" % self.cisco3850_4_wan0_ip_24)        
        
        
        
        self.cisco3850_5_ip = self.drive_data["cisco3850_5_ip"]
        self.cisco3850_5_ip_long = len(self.cisco3850_5_ip)
        if self.cisco3850_5_ip_long > 1:
            self.cisco3850_5_wan0_ip = self.cisco3850_5_ip[1]
            self.cisco3850_5_wan0_ip_24 = self.cisco3850_5_wan0_ip+'/24'        
            self.step.genInfo(" cisco3850_5_wan0_ip = %s" % self.cisco3850_5_wan0_ip)
            self.step.genInfo(" cisco3850_5_wan0_ip_24 = %s" % self.cisco3850_5_wan0_ip_24)         
        
        
        
        self.rtr1 = self.drive_data["rtr1_info"]
        self.rtr2 = self.drive_data["rtr2_info"]
        self.rtr3 = self.drive_data["rtr3_info"]
        self.rtr4 = self.drive_data["rtr4_info"]
        
        self.rtrDic1 = {}
        self.All_interface_ip_nexthop = self.drive_data["All_interface_ip_nexthop"]
        self.All_interface_ip_nexthop_long = len(self.All_interface_ip_nexthop)
        if self.All_interface_ip_nexthop_long > 1:
            for a in range(0,self.All_interface_ip_nexthop_long,3):
                b = a
                c = a
                c = c+1
                b = b+3
                self.rtrDic1.update({'%s' % self.All_interface_ip_nexthop[a]:self.All_interface_ip_nexthop[c:b]})
        self.step.genInfo(" ***** Following is rtrDic1. *****")
        self.step.genInfo(self.rtrDic1)               
        
        
        self.total_interface = []
        if self.All_interface_ip_nexthop_long > 1:
            for a in range(0,self.All_interface_ip_nexthop_long,3):
                self.total_interface.append(self.All_interface_ip_nexthop[a])
        if self.no_mgmt1 == "no":
            self.total_interface.append("mgmt1")
        self.step.genInfo("total_interface = %s" % self.total_interface)        
        
        self.rtrDic2 = {}
        self.All_interface_rtr_ip_nexthop = self.drive_data["All_interface_rtr_ip_nexthop"]
        self.All_interface_rtr_ip_nexthop_long = len(self.All_interface_rtr_ip_nexthop)
        if self.All_interface_rtr_ip_nexthop_long > 1:
            for a in range(0,self.All_interface_rtr_ip_nexthop_long,4):
                b = a
                c = a
                c = c+1
                b = b+4
                self.rtrDic2.update({'%s' % self.All_interface_rtr_ip_nexthop[a]:self.All_interface_rtr_ip_nexthop[c:b]})
        self.step.genInfo(" ***** Following is rtrDic2. *****")
        self.step.genInfo(self.rtrDic2)        
        
        
        self.rtrDic1_ipv4_ipv6 = {}
        self.All_interface_rtr_nexthop_ipv4_ipv6 = self.drive_data["All_interface_rtr_nexthop_ipv4_ipv6"]
        self.All_interface_rtr_nexthop_ipv4_ipv6_long = len(self.All_interface_rtr_nexthop_ipv4_ipv6)
        if self.All_interface_rtr_nexthop_ipv4_ipv6_long > 1:
            for a in range(0,self.All_interface_rtr_nexthop_ipv4_ipv6_long,6):
                b = a
                c = a
                c = c+1
                b = b+6
                self.rtrDic1_ipv4_ipv6.update({'%s' % self.All_interface_rtr_nexthop_ipv4_ipv6[a]:self.All_interface_rtr_nexthop_ipv4_ipv6[c:b]})
        self.step.genInfo(" ***** Following is rtrDic1_ipv4_ipv6. *****")
        self.step.genInfo(self.rtrDic1_ipv4_ipv6)
        
        
        
        
        
        
        
        
        ####################################################################
        self.cisco3850_4_portchannel1 = self.drive_data["cisco3850_4_portchannel1"]
        self.step.genInfo("cisco3850_4_portchannel1 = %s" % self.cisco3850_4_portchannel1)
        self.cisco3850_4_portchannel1_long = len(self.cisco3850_4_portchannel1)
        
        self.cisco3850_5_portchannel1 = self.drive_data["cisco3850_5_portchannel1"]
        self.step.genInfo("cisco3850_5_portchannel1 = %s" % self.cisco3850_5_portchannel1)
        self.cisco3850_5_portchannel1_long = len(self.cisco3850_5_portchannel1)
        
        self.cisco3850_4_portchannel1_vlan = self.drive_data["cisco3850_4_portchannel1_vlan"]
        self.step.genInfo("cisco3850_4_portchannel1_vlan = %s" % self.cisco3850_4_portchannel1_vlan)
        self.cisco3850_4_portchannel1_vlan_long = len(self.cisco3850_4_portchannel1_vlan)
        
        self.cisco3850_5_portchannel1_vlan = self.drive_data["cisco3850_5_portchannel1_vlan"]
        self.step.genInfo("cisco3850_5_portchannel1_vlan = %s" % self.cisco3850_5_portchannel1_vlan)
        self.cisco3850_5_portchannel1_vlan_long = len(self.cisco3850_5_portchannel1_vlan)
        

        
        
        self.wan_cisco3850_4_portchannel1 = self.drive_data["wan_cisco3850_4_portchannel1"]
        self.step.genInfo("wan_cisco3850_4_portchannel1 = %s" % self.wan_cisco3850_4_portchannel1)
        
        
        self.lan_cisco3850_5_portchannel1 = self.drive_data["lan_cisco3850_5_portchannel1"]
        self.step.genInfo("lan_cisco3850_5_portchannel1 = %s" % self.lan_cisco3850_5_portchannel1)
        
        #####################################################################
        #
        self.cisco3850_4_VLAN_portchannel1 = self.drive_data["wan_cisco3850_4_VLAN_portchannel1"]
        self.step.genInfo("cisco3850_4_VLAN_portchannel1 = %s" % self.cisco3850_4_VLAN_portchannel1)
        self.cisco3850_4_VLAN_portchannel1_long = len(self.cisco3850_4_VLAN_portchannel1)
        
        self.cisco3850_5_VLAN_portchannel1 = self.drive_data["lan_cisco3850_5_VLAN_portchannel1"]
        self.step.genInfo("cisco3850_5_VLAN_portchannel1 = %s" % self.cisco3850_5_VLAN_portchannel1)
        self.cisco3850_5_VLAN_portchannel1_long = len(self.cisco3850_5_VLAN_portchannel1)
        
        
        #####################################################################
        self.nexus_portchannel3070 = self.drive_data["nexus_portchannel3070"]
        self.step.genInfo("nexus_portchannel3070 = %s" % self.nexus_portchannel3070)
        
        self.nexus_portchannel3070_0 = self.drive_data["nexus_portchannel3070"][0]
        self.step.genInfo("nexus_portchannel3070_0 = %s" % self.nexus_portchannel3070_0)
        
        self.nexus_portchannel3070_1 = self.drive_data["nexus_portchannel3070"][1]
        self.step.genInfo("nexus_portchannel3070_1 = %s" % self.nexus_portchannel3070_1)
        
        self.nexus_portchannel3070_2 = self.drive_data["nexus_portchannel3070"][2]
        self.step.genInfo("nexus_portchannel3070_2 = %s" % self.nexus_portchannel3070_2)
        
        self.nexus_portchannel3070_3 = self.drive_data["nexus_portchannel3070"][3]
        self.step.genInfo("nexus_portchannel3070_3 = %s" % self.nexus_portchannel3070_3)
        
        self.nexus_portchannel3070_4 = self.drive_data["nexus_portchannel3070"][4]
        self.step.genInfo("nexus_portchannel3070_4 = %s" % self.nexus_portchannel3070_4)

        self.nexus_portchannel3070_5 = self.drive_data["nexus_portchannel3070"][5]
        self.step.genInfo("nexus_portchannel3070_5 = %s" % self.nexus_portchannel3070_5)
        
        
        self.nexus_native_vlan = self.drive_data["nexus_native_vlan"]
        self.step.genInfo("nexus_native_vlan = %s" % self.nexus_native_vlan)
        self.arista_native_vlan = self.drive_data["arista_native_vlan"]
        self.step.genInfo("arista_native_vlan = %s" % self.arista_native_vlan)
        

        self.cisco3850_4_native_vlan = self.drive_data["cisco3850_4_native_vlan"]
        self.step.genInfo("cisco3850_4_native_vlan = %s" % self.cisco3850_4_native_vlan)
        self.cisco3850_5_native_vlan = self.drive_data["cisco3850_5_native_vlan"]
        self.step.genInfo("cisco3850_5_native_vlan = %s" % self.cisco3850_5_native_vlan)

             
        self.nexus_twan0_native_vlan_num = self.nexus_native_vlan[1]
        self.step.genInfo(" nexus_twan0_native_vlan_num = %s" % self.nexus_twan0_native_vlan_num)
        
        self.twan_nexus_portchannel3070_ALL = self.drive_data["twan_nexus_portchannel3070"]
        self.twan_nexus_portchannel3070 = self.drive_data["twan_nexus_portchannel3070"]
        self.step.genInfo("twan_nexus_portchannel3070 = %s" % self.twan_nexus_portchannel3070)
        self.twan_nexus_portchannel3070_0 = self.drive_data["twan_nexus_portchannel3070"][0]
        self.step.genInfo("twan_nexus_portchannel3070_0 = %s" % self.twan_nexus_portchannel3070_0)
        
        self.twan_nexus_portchannel3070_1 = self.drive_data["twan_nexus_portchannel3070"][1]
        self.step.genInfo("twan_nexus_portchannel3070_1 = %s" % self.twan_nexus_portchannel3070_1)
        
        self.twan_nexus_portchannel3070_2 = self.drive_data["twan_nexus_portchannel3070"][2]
        self.step.genInfo("twan_nexus_portchannel3070_2 = %s" % self.twan_nexus_portchannel3070_2)        

        self.twan_nexus_portchannel3070_3 = self.drive_data["twan_nexus_portchannel3070"][3]
        self.step.genInfo("twan_nexus_portchannel3070_3 = %s" % self.twan_nexus_portchannel3070_3)

        self.twan_nexus_portchannel3070_4 = self.drive_data["twan_nexus_portchannel3070"][4]
        self.step.genInfo("twan_nexus_portchannel3070_4 = %s" % self.twan_nexus_portchannel3070_4)        
        
        self.twan_nexus_portchannel3070_allow = self.twan_nexus_portchannel3070_1+','+self.twan_nexus_portchannel3070_2
        #self.twan_nexus_portchannel3070_allow = self.drive_data["twan_nexus_portchannel3070"][1:3]
        self.step.genInfo("twan_nexus_portchannel3070_allow = %s" % self.twan_nexus_portchannel3070_allow)
        
        
        
        self.twan0_origin = self.drive_data["twan0_origin"]
        self.step.genInfo("twan0_origin = %s" % self.twan0_origin)
        
        self.twan0_origin_0 = self.drive_data["twan0_origin"][0]
        self.step.genInfo("twan0_origin_0 = %s" % self.twan0_origin_0)
        
        self.twan0_origin_1 = self.drive_data["twan0_origin"][1]
        self.step.genInfo("twan0_origin_1 = %s" % self.twan0_origin_1)        
        
        self.twan0_origin_2 = self.drive_data["twan0_origin"][2]
        self.step.genInfo("twan0_origin_2 = %s" % self.twan0_origin_2)        
        
        self.twan0_origin_3 = self.drive_data["twan0_origin"][3]
        self.step.genInfo("twan0_origin_3 = %s" % self.twan0_origin_3)

        self.twan0_origin_4 = self.drive_data["twan0_origin"][4]
        self.step.genInfo("twan0_origin_4 = %s" % self.twan0_origin_4)        
        
        self.twan0_origin_allow = self.drive_data["twan0_origin"][3]+','+self.twan0_origin_4
        self.step.genInfo("twan0_origin_allow = %s" % self.twan0_origin_allow)
        
        self.twan0_name = self.drive_data["twan0_origin"][5]
        self.step.genInfo("twan0_name= %s" % self.twan0_name)
        
        
        self.twan_origin_nexus_dic1 = {}
        self.twan_origin_nexus = self.drive_data["twan_origin"]
        self.twan_origin_nexus_long = len(self.twan_origin_nexus)
        if self.twan_origin_nexus_long > 1:
            for b in range(0,self.twan_origin_nexus_long,5):
                c = b
                c = c+5
                self.twan_origin_nexus_dic1.update({'%s' % self.twan_origin_nexus[b]:self.twan_origin_nexus[b:c]})
            self.step.genInfo("twan_origin_nexus_dic1 = %s" % self.twan_origin_nexus_dic1)
        
        
        self.wan_origin_cisco3850P_dic1 = {}
        self.wan_origin_cisco3850P = self.drive_data["wan_origin"]
        self.wan_origin_cisco3850P_long = len(self.wan_origin_cisco3850P)
        if self.wan_origin_cisco3850P_long > 1:
            for b in range(0,self.wan_origin_cisco3850P_long,5):
                c = b
                c = c+5
                self.wan_origin_cisco3850P_dic1.update({'%s' % self.wan_origin_cisco3850P[b]:self.wan_origin_cisco3850P[b:c]})
            self.step.genInfo("wan_origin_cisco3850P_dic1 = %s" % self.wan_origin_cisco3850P_dic1)
        
        
        
        
        self.twan0OriginV = []
        self.twan0OriginV.append(self.twan0_name)
        for b100 in range(4):
            self.twan0OriginV.append(self.twan0_origin[b100])
        self.twan0OriginV.append(self.twan0_origin_allow)  
        self.step.genInfo("twan0OriginV = %s" % self.twan0OriginV)
   

        
     
   
        self.twan1_origin = self.drive_data["twan1_origin"]
        self.step.genInfo("twan1_origin = %s" % self.twan1_origin)
        
        self.twan1_origin_0 = self.drive_data["twan1_origin"][0]
        self.step.genInfo("twan1_origin_0 = %s" % self.twan1_origin_0)
        
        self.twan1_origin_1 = self.drive_data["twan1_origin"][1]
        self.step.genInfo("twan1_origin_1 = %s" % self.twan1_origin_1)        
        
        self.twan1_origin_2 = self.drive_data["twan1_origin"][2]
        self.step.genInfo("twan0_origin_2 = %s" % self.twan0_origin_2)        
        
        self.twan1_origin_3 = self.drive_data["twan1_origin"][3]
        self.step.genInfo("twan1_origin_3 = %s" % self.twan1_origin_3)

        self.twan1_origin_4 = self.drive_data["twan1_origin"][4]
        self.step.genInfo("twan1_origin_4 = %s" % self.twan1_origin_4)        
        
        self.twan1_origin_allow = self.drive_data["twan1_origin"][3]+','+self.twan1_origin_4
        self.step.genInfo("twan1_origin_allow = %s" % self.twan1_origin_allow)        
        
        self.twan1_name = self.drive_data["twan1_origin"][5]
        self.step.genInfo("twan1_name= %s" % self.twan1_name)        
        
        
        
        self.twan1OriginV = []
        self.twan1OriginV.append(self.twan1_name)
        for b100 in range(4):
            self.twan1OriginV.append(self.twan1_origin[b100])
        self.twan1OriginV.append(self.twan1_origin_allow)  
        self.step.genInfo("twan1OriginV = %s" % self.twan1OriginV)        
        
        
        
        
        self.wan_linkbonding = self.drive_data["wan_linkbonding"]
        self.lan_linkbonding = self.drive_data["lan_linkbonding"]
        
        self.wan_list = self.drive_data["wan_list"]
        self.step.genInfo("wan_list = %s" % self.wan_list)
        self.wan_list_long = len(self.wan_list)
        self.step.genInfo("wan_list_long = %s" % self.wan_list_long)
        self.lan_list = self.drive_data["lan_list"]
        self.step.genInfo("lan_list = %s" % self.lan_list)
        

        
        
        
        self.copper_wan_list = self.drive_data["copper_wan_list"]
        self.copper_lan_list = self.drive_data["copper_lan_list"]
        self.copper_total_interface = self.copper_wan_list+self.copper_lan_list
        self.copper_total_interface.append("mgmt1")
        self.step.genInfo("copper_total_interface = %s" % self.copper_total_interface)
        
        
       
        self.nexus_native_vlan_Dic = {}
        for x1 in range(0,(len(self.wan_list)+1),2):
            x2 = x1+1
            self.step.genInfo("x1 = %s" % x1)
            self.step.genInfo("x2 = %s" % x2)
            self.step.genInfo("self.nexus_native_vlan[x1] = %s" % self.nexus_native_vlan[x1])
            self.step.genInfo("self.nexus_native_vlan[x2] = %s" % self.nexus_native_vlan[x2])
            self.nexus_native_vlan_Dic.update({"%s" % self.nexus_native_vlan[x1]: self.nexus_native_vlan[x2]})
        self.step.genInfo(" ***** Following is nexus_native_vlan_Dic. *****")
        self.step.genInfo(json.dumps(self.nexus_native_vlan_Dic,indent=4))          
        
        
        
        self.arista_native_vlan_Dic = {}
        for x1 in range(0,(len(self.lan_list)+1),2):
            x2 = x1+1
            self.step.genInfo("x1 = %s" % x1)
            self.step.genInfo("x2 = %s" % x2)
            self.step.genInfo("self.arista_native_vlan[x1] = %s" % self.arista_native_vlan[x1])
            self.step.genInfo("self.arista_native_vlan[x2] = %s" % self.arista_native_vlan[x2])
            self.arista_native_vlan_Dic.update({"%s" % self.arista_native_vlan[x1]: self.arista_native_vlan[x2]})
        self.step.genInfo(" ***** Following is arista_native_vlan_Dic. *****")
        self.step.genInfo(json.dumps(self.arista_native_vlan_Dic,indent=4))        
        
        
        
        self.cisco3850_4_native_vlan_Dic = {}
        for x1 in range(0,(len(self.copper_wan_list)+1),2):
            x2 = x1+1
            self.step.genInfo("x1 = %s" % x1)
            self.step.genInfo("x2 = %s" % x2)
            self.step.genInfo("self.cisco3850_4_native_vlan[x1] = %s" % self.cisco3850_4_native_vlan[x1])
            self.step.genInfo("self.cisco3850_4_native_vlan[x2] = %s" % self.cisco3850_4_native_vlan[x2])
            self.cisco3850_4_native_vlan_Dic.update({"%s" % self.cisco3850_4_native_vlan[x1]: self.cisco3850_4_native_vlan[x2]})
        self.step.genInfo(" ***** Following is cisco3850_4_native_vlan_Dic. *****")
        self.step.genInfo(json.dumps(self.cisco3850_4_native_vlan_Dic,indent=4))        
        
        
        self.cisco3850_5_native_vlan_Dic = {}
        for x1 in range(0,(len(self.copper_lan_list)+1),2):
            x2 = x1+1
            self.step.genInfo("x1 = %s" % x1)
            self.step.genInfo("x2 = %s" % x2)
            self.step.genInfo("self.cisco3850_5_native_vlan[x1] = %s" % self.cisco3850_5_native_vlan[x1])
            self.step.genInfo("self.cisco3850_5_native_vlan[x2] = %s" % self.cisco3850_5_native_vlan[x2])
            self.cisco3850_5_native_vlan_Dic.update({"%s" % self.cisco3850_5_native_vlan[x1]: self.cisco3850_5_native_vlan[x2]})
        self.step.genInfo(" ***** Following is cisco3850_5_native_vlan_Dic. *****")
        self.step.genInfo(json.dumps(self.cisco3850_5_native_vlan_Dic,indent=4))         
        
        
        
        
        self.nexus_ip_Dic = {}
        if len(self.wan_list) > 1:
            self.wan_list_long = len(self.wan_list)*2
            if self.wan_list_long > 1:
                for x1 in range(0,(len(self.wan_list)+1),2):
                    x2 = x1+1
                    self.step.genInfo("x1 = %s" % x1)
                    self.step.genInfo("x2 = %s" % x2)
                    self.step.genInfo("self.nexus_ip[x1] = %s" % self.nexus_ip[x1])
                    self.step.genInfo("self.nexus_ip[x2] = %s" % self.nexus_ip[x2])
                    self.nexus_ip_Dic.update({"%s" % self.nexus_ip[x1]: self.nexus_ip[x2]})
                self.step.genInfo(" ***** Following is nexus_ip_Dic. *****")
                self.step.genInfo(json.dumps(self.nexus_ip_Dic,indent=4))        
        
        
        
        self.arista_ip_Dic = {}
        if len(self.lan_list) > 1:
            self.lan_list_long = len(self.lan_list)*2
            if self.lan_list_long > 1:
                for x1 in range(0,self.lan_list_long,2):
                    x2 = x1+1
                    self.step.genInfo("x1 = %s" % x1)
                    self.step.genInfo("x2 = %s" % x2)
                    self.step.genInfo("self.arista_ip[x1] = %s" % self.arista_ip[x1])
                    self.step.genInfo("self.arista_ip[x2] = %s" % self.arista_ip[x2])
                    self.arista_ip_Dic.update({"%s" % self.arista_ip[x1]: self.arista_ip[x2]})
                self.step.genInfo(" ***** Following is arista_ip_Dic. *****")
                self.step.genInfo(json.dumps(self.arista_ip_Dic,indent=4))          
        
        
        self.cisco3850_4_ip_Dic = {}
        if len(self.copper_wan_list) > 1:
            self.wan_list_long = len(self.copper_wan_list)*2
            if self.wan_list_long > 1:
                for x1 in range(0,self.wan_list_long,2):
                    x2 = x1+1
                    self.step.genInfo("x1 = %s" % x1)
                    self.step.genInfo("x2 = %s" % x2)
                    self.step.genInfo("self.cisco3850_4_ip[x1] = %s" % self.cisco3850_4_ip[x1])
                    self.step.genInfo("self.cisco3850_4_ip[x2] = %s" % self.cisco3850_4_ip[x2])
                    self.cisco3850_4_ip_Dic.update({"%s" % self.cisco3850_4_ip[x1]: self.cisco3850_4_ip[x2]})
                self.step.genInfo(" ***** Following is cisco3850_4_ip_Dic. *****")
                self.step.genInfo(json.dumps(self.cisco3850_4_ip_Dic,indent=4))          
        
        
        self.cisco3850_5_ip_Dic = {}
        if len(self.copper_lan_list) > 1:
            self.lan_list_long = len(self.copper_lan_list)*2
            #self.step.genInfo(self.lan_list_long)
            if self.lan_list_long > 1:
                for x1 in range(0,self.lan_list_long,2):
                    x2 = x1+1
                    self.step.genInfo("x1 = %s" % x1)
                    self.step.genInfo("x2 = %s" % x2)
                    self.step.genInfo("self.cisco3850_5_ip[x1] = %s" % self.cisco3850_5_ip[x1])
                    self.step.genInfo("self.cisco3850_5_ip[x2] = %s" % self.cisco3850_5_ip[x2])
                    self.cisco3850_5_ip_Dic.update({"%s" % self.cisco3850_5_ip[x1]: self.cisco3850_5_ip[x2]})
                self.step.genInfo(" ***** Following is cisco3850_5_ip_Dic. *****")
                self.step.genInfo(json.dumps(self.cisco3850_5_ip_Dic,indent=4))         
        
        
        
        self.arista_portchannel810 = self.drive_data["arista_portchannel810"]
        self.step.genInfo("arista_portchannel810 = %s" % self.arista_portchannel810)
        
        self.arista_portchannel810_0 = self.drive_data["arista_portchannel810"][0]
        self.step.genInfo("arista_portchannel810_0 = %s" % self.arista_portchannel810_0)
        
        self.arista_portchannel810_1 = self.drive_data["arista_portchannel810"][1]
        self.step.genInfo("arista_portchannel810_1 = %s" % self.arista_portchannel810_1)
        
        self.arista_portchannel810_2 = self.drive_data["arista_portchannel810"][2]
        self.step.genInfo("arista_portchannel810_2 = %s" % self.arista_portchannel810_2)
        
        self.arista_portchannel810_3 = self.drive_data["arista_portchannel810"][3]
        self.step.genInfo("arista_portchannel810_3 = %s" % self.arista_portchannel810_3)
        
        self.arista_portchannel810_4 = self.drive_data["arista_portchannel810"][4]
        self.step.genInfo("arista_portchannel810_4 = %s" % self.arista_portchannel810_4)

        self.arista_portchannel810_5 = self.drive_data["arista_portchannel810"][5]
        self.step.genInfo("arista_portchannel810_5 = %s" % self.arista_portchannel810_5)
        
        self.arista_portchannel810_allow_all = self.drive_data["arista_portchannel810"][4]+','+self.arista_portchannel810_5
        
		#self.step.genInfo("arista_portchannel810_allow_all = %s" % self.arista_portchannel810_allow_all)
        
        
        
        
        self.tlan_arista_portchannel810_ALL = self.drive_data["tlan_arista_portchannel810"]
        self.tlan_arista_portchannel810 = self.drive_data["tlan_arista_portchannel810"]
        self.step.genInfo("tlan_arista_portchannel810 = %s" % self.tlan_arista_portchannel810)
        self.tlan_arista_portchannel810_0 = self.drive_data["tlan_arista_portchannel810"][0]
        self.step.genInfo("tlan_arista_portchannel810_0 = %s" % self.tlan_arista_portchannel810_0)
        
        self.tlan_arista_portchannel810_1 = self.drive_data["tlan_arista_portchannel810"][1]
        self.step.genInfo("tlan_arista_portchannel810_1 = %s" % self.tlan_arista_portchannel810_1)
        
        self.tlan_arista_portchannel810_2 = self.drive_data["tlan_arista_portchannel810"][2]
        self.step.genInfo("tlan_arista_portchannel810_2 = %s" % self.tlan_arista_portchannel810_2)        

        self.tlan_arista_portchannel810_3 = self.drive_data["tlan_arista_portchannel810"][3]
        self.step.genInfo("tlan_arista_portchannel810_3 = %s" % self.tlan_arista_portchannel810_3)

        #self.tlan_arista_portchannel810_4 = self.drive_data["tlan_arista_portchannel810"][4]
        #self.step.genInfo("tlan_arista_portchannel810_4 = %s" % self.tlan_arista_portchannel810_4)        
        
        self.tlan_arista_portchannel810_allow = self.tlan_arista_portchannel810_1+','+self.tlan_arista_portchannel810_2
        #self.twan_nexus_portchannel3070_allow = self.drive_data["twan_nexus_portchannel3070"][1:3]
        self.step.genInfo("tlan_arista_portchannel810_allow = %s" % self.tlan_arista_portchannel810_allow)
                
        
        
        self.tlan0_origin = self.drive_data["tlan0_origin"]
        self.step.genInfo("tlan0_origin = %s" % self.tlan0_origin)
        
        self.tlan0_origin_0 = self.drive_data["tlan0_origin"][0]
        self.step.genInfo("tlan0_origin_0 = %s" % self.tlan0_origin_0)
        
        self.tlan0_origin_1 = self.drive_data["tlan0_origin"][1]
        self.step.genInfo("tlan0_origin_1 = %s" % self.tlan0_origin_1)        
        
        self.tlan0_origin_2 = self.drive_data["tlan0_origin"][2]
        self.step.genInfo("tlan0_origin_2 = %s" % self.tlan0_origin_2)        
        
        self.tlan0_origin_3 = self.drive_data["tlan0_origin"][3]
        self.step.genInfo("tlan0_origin_3 = %s" % self.tlan0_origin_3)

        self.tlan0_origin_4 = self.drive_data["tlan0_origin"][4]
        self.step.genInfo("tlan0_origin_4 = %s" % self.tlan0_origin_4)        
        
        self.tlan0_origin_allow = self.drive_data["tlan0_origin"][3]+','+self.tlan0_origin_4
        self.step.genInfo("tlan0_origin_allow = %s" % self.tlan0_origin_allow)
        
        self.tlan0_name = self.drive_data["tlan0_origin"][5]
        self.step.genInfo("tlan0_name= %s" % self.tlan0_name)
        
        
        
        self.tlan_origin_arista_dic1 = {}
        self.tlan_origin_arista = self.drive_data["tlan_origin"]
        self.tlan_origin_arista_long = len(self.tlan_origin_arista)
        if self.tlan_origin_arista_long > 1:
            for b in range(0,self.tlan_origin_arista_long,5):
                c = b
                c = c+5
                self.tlan_origin_arista_dic1.update({'%s' % self.tlan_origin_arista[b]:self.tlan_origin_arista[b:c]})
            self.step.genInfo("tlan_origin_arista_dic1 = %s" % self.tlan_origin_arista_dic1)
        
        
        self.lan_origin_cisco3850N_dic1 = {}
        self.lan_origin_cisco3850N = self.drive_data["lan_origin"]
        self.lan_origin_cisco3850N_long = len(self.lan_origin_cisco3850N)
        if self.lan_origin_cisco3850N_long > 1:
            for b in range(0,self.lan_origin_cisco3850N_long,5):
                c = b
                c = c+5
                self.lan_origin_cisco3850N_dic1.update({'%s' % self.lan_origin_cisco3850N[b]:self.lan_origin_cisco3850N[b:c]})
            self.step.genInfo("lan_origin_cisco3850N_dic1 = %s" % self.lan_origin_cisco3850N_dic1)
                
        
        
        
        
        self.tlan0OriginV = []
        self.tlan0OriginV.append(self.tlan0_name)
        for b100 in range(4):
            self.tlan0OriginV.append(self.tlan0_origin[b100])
        self.tlan0OriginV.append(self.tlan0_origin_allow)  
        self.step.genInfo("tlan0OriginV = %s" % self.tlan0OriginV)
           
        
        
        
  
        self.tlan1_origin = self.drive_data["tlan1_origin"]
        self.step.genInfo("tlan1_origin = %s" % self.tlan1_origin)
        
        self.tlan1_origin_0 = self.drive_data["tlan1_origin"][0]
        self.step.genInfo("tlan1_origin_0 = %s" % self.tlan1_origin_0)
        
        self.tlan1_origin_1 = self.drive_data["tlan1_origin"][1]
        self.step.genInfo("tlan1_origin_1 = %s" % self.tlan1_origin_1)        
        
        self.tlan1_origin_2 = self.drive_data["tlan1_origin"][2]
        self.step.genInfo("tlan0_origin_2 = %s" % self.tlan0_origin_2)        
        
        self.tlan1_origin_3 = self.drive_data["tlan1_origin"][3]
        self.step.genInfo("tlan1_origin_3 = %s" % self.tlan1_origin_3)

        self.tlan1_origin_4 = self.drive_data["tlan1_origin"][4]
        self.step.genInfo("tlan1_origin_4 = %s" % self.tlan1_origin_4)        
        
        self.tlan1_origin_allow = self.drive_data["tlan1_origin"][3]+','+self.tlan1_origin_4
        self.step.genInfo("tlan1_origin_allow = %s" % self.tlan1_origin_allow)        
        
        self.tlan1_name = self.drive_data["tlan1_origin"][5]
        self.step.genInfo("tlan1_name= %s" % self.tlan1_name)                
        
        
        
        self.tlan1OriginV = []
        self.tlan1OriginV.append(self.tlan1_name)
        for b100 in range(4):
            self.tlan1OriginV.append(self.tlan1_origin[b100])
        self.tlan1OriginV.append(self.tlan1_origin_allow)  
        self.step.genInfo("tlan1OriginV = %s" % self.tlan1OriginV)        
        
        self.all_appOriginDic1 = {}
        self.all_appOriginDic1 = self.build_appOriginDic1(self.all_appOriginDic1,self.twan0OriginV)
        self.all_appOriginDic1 = self.build_appOriginDic1(self.all_appOriginDic1,self.twan1OriginV)
        self.all_appOriginDic1 = self.build_appOriginDic1(self.all_appOriginDic1,self.tlan0OriginV)
        self.all_appOriginDic1 = self.build_appOriginDic1(self.all_appOriginDic1,self.tlan1OriginV)
        self.step.genInfo(" *** all_appOriginDic1 ***")
        self.step.genInfo(json.dumps(self.all_appOriginDic1,indent=4))
        self.step.genInfo(" *** all_appOriginDic1 ***")
        
        self.arista_tg_native_vlan = self.drive_data["arista_tg_native_vlan"]
        self.step.genInfo(" arista_tg_native_vlan = %s" % self.arista_tg_native_vlan)
        self.arista_tg_all_allow_vlan = self.drive_data["arista_tg_native_vlan"][4]+','+self.drive_data["arista_tg_native_vlan"][5]+','+self.drive_data["arista_tg_native_vlan"][6]
        self.step.genInfo("arista_tg_all_allow_vlan = %s" % self.arista_tg_all_allow_vlan)

        self.twan_nexus_vlan_portchannel3070_0 = self.drive_data["twan_nexus_vlan_portchannel3070"][0]
        self.step.genInfo("twan_nexus_vlan_portchannel3070_0 = %s" % self.twan_nexus_vlan_portchannel3070_0)
        self.twan_nexus_vlan_portchannel3070_1 = self.drive_data["twan_nexus_vlan_portchannel3070"][1]
        self.step.genInfo("twan_nexus_vlan_portchannel3070_1 = %s" % self.twan_nexus_vlan_portchannel3070_1)
        self.twan_nexus_vlan_portchannel3070_2 = self.drive_data["twan_nexus_vlan_portchannel3070"][2]
        self.step.genInfo("twan_nexus_vlan_portchannel3070_2 = %s" % self.twan_nexus_vlan_portchannel3070_2)
        self.twan_nexus_vlan_portchannel3070_3 = self.drive_data["twan_nexus_vlan_portchannel3070"][3]
        self.step.genInfo("twan_nexus_vlan_portchannel3070_3 = %s" % self.twan_nexus_vlan_portchannel3070_3)
        self.twan_nexus_vlan_portchannel3070_4 = self.drive_data["twan_nexus_vlan_portchannel3070"][4]
        self.step.genInfo("twan_nexus_vlan_portchannel3070_4 = %s" % self.twan_nexus_vlan_portchannel3070_4)
        #self.twan_nexus_vlan_portchannel3070_5 = self.drive_data["twan_nexus_vlan_portchannel3070"][5]
        #self.step.genInfo("twan_nexus_vlan_portchannel3070_5 = %s" % self.twan_nexus_vlan_portchannel3070_5)
        #self.twan_nexus_vlan_portchannel3070_6 = self.drive_data["twan_nexus_vlan_portchannel3070"][6]
        #self.step.genInfo("twan_nexus_vlan_portchannel3070_6 = %s" % self.twan_nexus_vlan_portchannel3070_6)
        
        
        
        
        
        self.twan_nexus_vlan_portchannel3070_int_general_0 = self.drive_data["twan_nexus_vlan_portchannel3070_int_general"][0]
        self.step.genInfo("twan_nexus_vlan_portchannel3070_int_general_0 = %s" % self.twan_nexus_vlan_portchannel3070_int_general_0)
        self.twan_nexus_vlan_portchannel3070_int_general_1 = self.drive_data["twan_nexus_vlan_portchannel3070_int_general"][1]
        self.step.genInfo("twan_nexus_vlan_portchannel3070_int_general_1 = %s" % self.twan_nexus_vlan_portchannel3070_int_general_1)
        self.twan_nexus_vlan_portchannel3070_int_general_2 = self.drive_data["twan_nexus_vlan_portchannel3070_int_general"][2]
        self.step.genInfo("twan_nexus_vlan_portchannel3070_int_general_2 = %s" % self.twan_nexus_vlan_portchannel3070_int_general_2)
        self.twan_nexus_vlan_portchannel3070_int_general_3 = self.drive_data["twan_nexus_vlan_portchannel3070_int_general"][3]
        self.step.genInfo("twan_nexus_vlan_portchannel3070_int_general_3 = %s" % self.twan_nexus_vlan_portchannel3070_int_general_3)
        self.twan_nexus_vlan_portchannel3070_int_general_4 = self.drive_data["twan_nexus_vlan_portchannel3070_int_general"][4]
        self.step.genInfo("twan_nexus_vlan_portchannel3070_int_general_4 = %s" % self.twan_nexus_vlan_portchannel3070_int_general_4)
        self.twan_nexus_vlan_portchannel3070_int_general_5 = self.drive_data["twan_nexus_vlan_portchannel3070_int_general"][5]
        self.step.genInfo("twan_nexus_vlan_portchannel3070_int_general_5 = %s" % self.twan_nexus_vlan_portchannel3070_int_general_5)        
        #self.twan_nexus_vlan_portchannel3070_int_general_6 = self.drive_data["twan_nexus_vlan_portchannel3070_int_general"][6]
        #self.step.genInfo("twan_nexus_vlan_portchannel3070_int_general_6 = %s" % self.twan_nexus_vlan_portchannel3070_int_general_6)
        
        
        
        self.tlan_arista_vlan_portchannel810_ALL = self.drive_data["tlan_arista_vlan_portchannel810"]
        self.tlan_arista_vlan_portchannel810_0 = self.drive_data["tlan_arista_vlan_portchannel810"][0]
        self.step.genInfo("tlan_arista_vlan_portchannel810_0 = %s" % self.tlan_arista_vlan_portchannel810_0)
        self.tlan_arista_vlan_portchannel810_1 = self.drive_data["tlan_arista_vlan_portchannel810"][1]
        self.step.genInfo("tlan_arista_vlan_portchannel810_1 = %s" % self.tlan_arista_vlan_portchannel810_1)
        self.tlan_arista_vlan_portchannel810_2 = self.drive_data["tlan_arista_vlan_portchannel810"][2]
        self.step.genInfo("tlan_arista_vlan_portchannel810_2 = %s" % self.tlan_arista_vlan_portchannel810_2)
        self.tlan_arista_vlan_portchannel810_3 = self.drive_data["tlan_arista_vlan_portchannel810"][3]
        self.step.genInfo("tlan_arista_vlan_portchannel810_3 = %s" % self.tlan_arista_vlan_portchannel810_3)
        self.tlan_arista_vlan_portchannel810_4 = self.drive_data["tlan_arista_vlan_portchannel810"][4]
        self.step.genInfo("tlan_arista_vlan_portchannel810_4 = %s" % self.tlan_arista_vlan_portchannel810_4)




        self.tlan_arista_vlan_portchannel810_int_general_0 = self.drive_data["tlan_arista_vlan_portchannel810_int_general"][0]
        self.step.genInfo("tlan_arista_vlan_portchannel810_int_general_0 = %s" % self.tlan_arista_vlan_portchannel810_int_general_0)
        self.tlan_arista_vlan_portchannel810_int_general_1 = self.drive_data["tlan_arista_vlan_portchannel810_int_general"][1]
        self.step.genInfo("tlan_arista_vlan_portchannel810_int_general_1 = %s" % self.tlan_arista_vlan_portchannel810_int_general_1)
        self.tlan_arista_vlan_portchannel810_int_general_2 = self.drive_data["tlan_arista_vlan_portchannel810_int_general"][2]
        self.step.genInfo("tlan_arista_vlan_portchannel810_int_general_2 = %s" % self.tlan_arista_vlan_portchannel810_int_general_2)
        self.tlan_arista_vlan_portchannel810_int_general_3 = self.drive_data["tlan_arista_vlan_portchannel810_int_general"][3]
        self.step.genInfo("tlan_arista_vlan_portchannel810_int_general_3 = %s" % self.tlan_arista_vlan_portchannel810_int_general_3)
        self.tlan_arista_vlan_portchannel810_int_general_4 = self.drive_data["tlan_arista_vlan_portchannel810_int_general"][4]
        self.step.genInfo("tlan_arista_vlan_portchannel810_int_general_4 = %s" % self.tlan_arista_vlan_portchannel810_int_general_4)
        #self.twan_nexus_vlan_portchannel3070_int_general_5 = self.drive_data["twan_nexus_vlan_portchannel3070_int_general"][5]
        #self.step.genInfo("twan_nexus_vlan_portchannel3070_int_general_5 = %s" % self.twan_nexus_vlan_portchannel3070_int_general_5) 

        self.twan0bewan0 = self.drive_data["twan_be_wan"][0]
        self.step.genInfo("twan0bewan0 = %s" % self.twan0bewan0)
        self.twan1bewan1 = self.drive_data["twan_be_wan"][1]
        self.step.genInfo("twan1bewan1 = %s" % self.twan1bewan1)
        self.twan2bewan2 = self.drive_data["twan_be_wan"][2]
        self.step.genInfo("twan2bewan2 = %s" % self.twan2bewan2)

        self.tlan0belan0 = self.drive_data["tlan_be_lan"][0]
        self.step.genInfo("tlan0belan0 = %s" % self.tlan0belan0)  
        self.tlan1belan1 = self.drive_data["tlan_be_lan"][1]
        self.step.genInfo("tlan1belan1 = %s" % self.tlan1belan1)
        self.tlan2belan2 = self.drive_data["tlan_be_lan"][2]
        self.step.genInfo("tlan2belan2 = %s" % self.tlan2belan2)
 
 
        self.is_wan = self.drive_data["is_wan"][0]
        self.step.genInfo("is_wan = %s" % self.is_wan)
        self.is_lan = self.drive_data["is_lan"][0]
        self.step.genInfo("is_lan = %s" % self.is_lan) 


        self.twan_origin_native_vlan_interface = self.drive_data["twan_origin_native_vlan_interface"]
        self.step.genInfo(" twan_origin_native_vlan_interface = %s" % self.twan_origin_native_vlan_interface)
        
        self.twan_origin_native_direct_interface = self.drive_data["twan_origin_native_direct_interface"]
        self.step.genInfo(" twan_origin_native_direct_interface = %s" % self.twan_origin_native_direct_interface)
        
        
        self.tlan_origin_native_vlan_interface = self.drive_data["tlan_origin_native_vlan_interface"]
        self.step.genInfo(" tlan_origin_native_vlan_interface = %s" % self.tlan_origin_native_vlan_interface)        

        self.tlan_origin_native_direct_interface = self.drive_data["tlan_origin_native_direct_interface"]
        self.step.genInfo(" tlan_origin_native_direct_interface = %s" % self.tlan_origin_native_direct_interface) 





        self.twan_origin_nativeVlanDic = {}
        for x1 in range(0,(len(self.wan_list)+1),2):
            x2 = x1+1
            #self.step.genInfo("x1 = %s" % x1)
            #self.step.genInfo("x2 = %s" % x2)
            #self.step.genInfo("self.twan_origin_native_vlan_interface[x1] = %s" % self.twan_origin_native_vlan_interface[x1])
            #self.step.genInfo("self.twan_origin_native_vlan_interface[x2] = %s" % self.twan_origin_native_vlan_interface[x2])
            self.twan_origin_nativeVlanDic.update({"%s" % self.twan_origin_native_vlan_interface[x1]: self.twan_origin_native_vlan_interface[x2]})
        self.step.genInfo(" ***** Following is twan_origin_native_vlan_Dic. *****")
        self.step.genInfo(json.dumps(self.twan_origin_nativeVlanDic,indent=4))      



        self.twan_origin_nativeDirectDic = {}
        for x1 in range(0,(len(self.wan_list)+1),2):
            x2 = x1+1
            #self.step.genInfo("x1 = %s" % x1)
            #self.step.genInfo("x2 = %s" % x2)
            #self.step.genInfo("self.twan_origin_native_direct_interface[x1] = %s" % self.twan_origin_native_direct_interface[x1])
            #self.step.genInfo("self.twan_origin_native_direct_interface[x2] = %s" % self.twan_origin_native_direct_interface[x2])
            self.twan_origin_nativeDirectDic.update({"%s" % self.twan_origin_native_direct_interface[x1]: self.twan_origin_native_direct_interface[x2]})
        self.step.genInfo(" ***** Following is twan_origin_native_direct_Dic. *****")
        self.step.genInfo(json.dumps(self.twan_origin_nativeDirectDic,indent=4)) 





        self.tlan_origin_nativeVlanDic = {}
        for x1 in range(0,(len(self.lan_list)+1),2):
            x2 = x1+1
            #self.step.genInfo("x1 = %s" % x1)
            #self.step.genInfo("x2 = %s" % x2)
            #self.step.genInfo("self.tlan_origin_native_vlan_interface[x1] = %s" % self.tlan_origin_native_vlan_interface[x1])
            #self.step.genInfo("self.tlan_origin_native_vlan_interface[x2] = %s" % self.tlan_origin_native_vlan_interface[x2])
            self.tlan_origin_nativeVlanDic.update({"%s" % self.tlan_origin_native_vlan_interface[x1]: self.tlan_origin_native_vlan_interface[x2]})
        self.step.genInfo(" ***** Following is tlan_origin_native_vlan_Dic. *****")
        self.step.genInfo(json.dumps(self.tlan_origin_nativeVlanDic,indent=4))


     


        self.tlan_origin_nativeDirectDic = {}
        for x1 in range(0,(len(self.lan_list)+1),2):
            x2 = x1+1
            #self.step.genInfo("x1 = %s" % x1)
            #self.step.genInfo("x2 = %s" % x2)
            #self.step.genInfo("self.tlan_origin_native_direct_interface[x1] = %s" % self.tlan_origin_native_direct_interface[x1])
            #self.step.genInfo("self.tlan_origin_native_direct_interface[x2] = %s" % self.tlan_origin_native_direct_interface[x2])
            self.tlan_origin_nativeDirectDic.update({"%s" % self.tlan_origin_native_direct_interface[x1]: self.tlan_origin_native_direct_interface[x2]})
        self.step.genInfo(" ***** Following is tlan_origin_native_direct_Dic. *****")
        self.step.genInfo(json.dumps(self.tlan_origin_nativeDirectDic,indent=4)) 


        self.nexus_port_channel_name = self.drive_data["nexus_port_channel_name"]
        self.step.genInfo(" nexus_port_channel_name = %s" % self.nexus_port_channel_name)

        self.arista_port_channel_name = self.drive_data["arista_port_channel_name"]
        self.step.genInfo(" arista_port_channel_name = %s" % self.arista_port_channel_name)
 
 
        self.origin_nexus_portchannel3070_ALL = self.drive_data["origin_nexus_portchannel3070"]
        self.step.genInfo(" origin_nexus_portchannel3070_ALL = %s" % self.origin_nexus_portchannel3070_ALL)
 
        self.origin_arista_portchannel810_ALL = self.drive_data["origin_arista_portchannel810"]
        self.step.genInfo(" origin_arista_portchannel810_ALL = %s" % self.origin_arista_portchannel810_ALL)
 
 
        self.All_interface_ip_mac = self.drive_data["All_interface_ip_mac"]
        self.All_interface_ip_mac_dic1 = {}
        self.All_interface_ip_mac_long = len(self.All_interface_ip_mac)
        self.step.genInfo(" All_interface_ip_mac_long = %s" % self.All_interface_ip_mac_long)
        for a in range(0,self.All_interface_ip_mac_long,3):   
            b = a
            b = b+1
            c = a
            c = c+3
            #self.step.genInfo("c = %s" % c)
            #if c <= 20:
            self.All_interface_ip_mac_dic1.update({'%s' % self.All_interface_ip_mac[a]:self.All_interface_ip_mac[b:c]})
        self.step.genInfo("All_interface_ip_mac_dic1 = %s" % self.All_interface_ip_mac_dic1)
 
 
 
        self.step.genInfo(" ===================== drive data end ==================== ")
        #self.sp_names = ['NSS2-ECSP']
        #self.sp_names = ['NSS2-ECLH']         
        #self.sp_names = ['nss2-ecxlp-25G-2']
        #self.mgmt0_nexthop = "<redacted-ip>"
        #self.mgmt1_nexthop = "<redacted-ip>"
        #self.sp_names = ['NSS2-ECXLH']
        #self.sp_names = ['NSS2-ecxs1']
        #self.sp_names = ['NSS2-eclp']
        self.step.genInfo(" The appliance under test is sp_names = %s " % self.sp_names)
        self.skip_errors = True
        
        # appliances eclb is hub, ecxl,ecxlp are spokes.
        self.init()
        self.sps = []
        self.step.genInfo(" BEFORE login sp_names: %s" % self.sp_names)
        for name in self.sp_names:
            self.step.genInfo(" Inside name : %s" % name)
            sp_conf = ApMgmGlobals.getApplianceByIndex(name)
            self.sps.append(sp_conf)
        self.spsessions = [ApplianceSession(x) for x in self.sps]
        self.spsession_shell = ApplianceSession(self.sps[0])
        #applianceCliToShell(self.spsession_shell)
        self.spsession_shell1 = ApplianceSession(self.sps[0])
        self.spsessions[0].execute("logging local notice")
        #applianceCliToShell(self.spsession_shell1)
        self.spsessions[0].flush()
        self.spsession_shell.flush()
        self.spsession_shell1.flush()
        #applianceShellToCli(self.spsession_shell)
        #applianceShellToCli(self.spsession_shell1)  
        #self.spsessions[0].execute("logging local notice") 
        #breakpoint()        
        self.gmsrest = GmsRest()
        self.fCli = FlowsCli()
        
        #self.gmsrest.renameInterfaceLabels()
        #self.lan_labels = self.gmsrest.getLANLabels()
        #self.wan_labels = self.gmsrest.getWANLabels()
        #configLocalSubnetsSharing(self.spsessions[0], status="enable", side='both')
        #configLocalSubnetsSharing(self.spsessions[1], status="enable", side='both')
        self.spsessions[0].execute("system auto-subnet add-local-lan enable")
        self.spsessions[0].execute("system auto-subnet add-local-wan enable")
        self.spsessions[0].execute("system auto-subnet segment 0 add-local-lan enable")
        self.spsessions[0].execute("system auto-subnet segment 0 add-local-wan enable")
        
        self.spsessions[1].execute("system auto-subnet add-local-lan enable")
        self.spsessions[1].execute("system auto-subnet add-local-wan enable")
        self.spsessions[1].execute("system auto-subnet segment 0 add-local-lan enable")
        self.spsessions[1].execute("system auto-subnet segment 0 add-local-wan enable")
        #self.tb_params = ApMgmGlobals.getTestbed().testbed['parameters']
        #self.step.genInfo(json.dumps(self.tb_params, indent=4))        
                              
        self.settingLog_CLI()
        #self.settingLogLevel()
        
        #self.app_neid = self.get_ne_id(self.sp_names[0])
        #self.app_neid = "4.NE"
        #self.step.genInfo(" %s nePk : %s" % (self.sp_names[0], self.app_neid))
        
        #self.intf10 = self.getAll_InterfaceName()

        self.appliance_interface_speed = self.drive_data["Appliance_Interface_Speed"]
        self.appliance_interf_speed = {}
        slist = []
        if len(self.appliance_interface_speed) > 1:
            self.appliance_interface_speed.append('end')
            for a in range(1,len(self.appliance_interface_speed)):
                m1 = re.search('(twan|wan|tlan|lan)', self.appliance_interface_speed[a])
                m2 = re.search('end', self.appliance_interface_speed[a])
                if m1 == None and m2 == None:
                    slist.append(self.appliance_interface_speed[a])
                    self.step.genInfo("now slist = %s" % slist)
                else:
                    t1 = len(slist)+1
                    y = a - t1
                    if len(self.appliance_interf_speed) == 0:
                        self.appliance_interf_speed.update({'%s' % self.appliance_interface_speed[0]:slist})
                    else:
                        self.appliance_interf_speed.update({'%s' % self.appliance_interface_speed[y]:slist})
                    slist = []
            self.step.genInfo(" ******************** appliance interface Speed_dic ************************ ")
            self.step.genInfo(json.dumps(self.appliance_interf_speed,indent=4))

        self.L3Switch_interface_speed = self.drive_data["L3Switch_Interface_Speed"]
        self.L3Switch_interf_speed = {}
        slist = []
        if len(self.L3Switch_interface_speed) > 1:
            self.L3Switch_interface_speed.append('end')
            for a in range(1,len(self.L3Switch_interface_speed)):
                m1 = re.search('(twan|wan|tlan|lan)', self.L3Switch_interface_speed[a])
                m2 = re.search('end', self.L3Switch_interface_speed[a])
                if m1 == None and m2 == None:
                    slist.append(self.L3Switch_interface_speed[a])
                    self.step.genInfo("now slist = %s" % slist)
                else:
                    t1 = len(slist)+1
                    y = a - t1
                    if len(self.L3Switch_interf_speed) == 0:
                        self.L3Switch_interf_speed.update({'%s' % self.L3Switch_interface_speed[0]:slist})
                    else:
                        self.L3Switch_interf_speed.update({'%s' % self.L3Switch_interface_speed[y]:slist})
                    slist = []
            self.step.genInfo(" ******************** L3Switch INterface Speed_dic ************************ ")
            self.step.genInfo(json.dumps(self.L3Switch_interf_speed,indent=4))



        self.intf10 = self.drive_data["all_fiber_interface"]
        self.step.genInfo(" all fiber interface names = %s" % self.intf10)
        
        self.intf20Mgmt = self.drive_data["all_fiber_interface_and_mgmt0_mgmt1"]
        self.step.genInfo(" first fiber intf20Mgmt = %s" % self.intf20Mgmt)
        self.intf30Mgmt1 = self.drive_data["all_fiber_interface_and_mgmt1"]
        self.step.genInfo(" first fiber intf30Mgmt1= %s" % self.intf30Mgmt1)
        self.intf40Mgmt0 = self.drive_data["all_fiber_interface_and_mgmt0"]
        self.step.genInfo(" first fiber intf40Mgmt0= %s" % self.intf40Mgmt0)
        # self.onlywan, self.onlylan are for all the wan or twan ports, same thing for tlan, lan. 
        self.onlylan = []
        self.onlywan = []
        self.onlytwan = []
        self.onlytlan = []
        # self.justwan, self.justlan are for all the wan port or lan port ONLY, no twan, tlan.
        self.justwan = []
        self.justlan = []
        
        self.total = len(self.intf10)
        for z in self.intf10:
            #self.step.genInfo(z)
            m1 = re.search(r'^t?lan\d', z)
            #m1 = re.search(r'^twan%s' % z, a[z])
            if m1 != None:
                self.onlylan.append(m1.group())
        
       
        for z in self.intf10:
            #self.step.genInfo(z)
            #m1 = re.search(r'^t?lan\d', z)
            m1 = re.search(r'^t?wan\d', z)
            if m1 != None:
                self.onlywan.append(m1.group())       
       
       
        for z in self.intf10:
            m1 = re.search(r'^tlan\d', z)
            #m1 = re.search(r'^twan%s' % z, a[z])
            if m1 != None:
                self.onlytlan.append(m1.group())
       
       
        for z in self.intf10:
            m1 = re.search(r'^twan\d', z)
            if m1 != None:
                self.onlytwan.append(m1.group())       
       
       

       
       
       
        #self.step.genInfo(" =========== onlywan ===================== ")
        self.step.genInfo("onlywan = %s" % self.onlywan)
        #self.step.genInfo(" =========== onlywan ===================== ")             
        self.step.genInfo("onlylan = %s" % self.onlylan)   

        #self.intf20Mgmt.append("mgmt0")
        #self.intf20Mgmt.append("mgmt1")
        #self.intf30Mgmt1.append("mgmt1")
        #self.intf40Mgmt0.append("mgmt0")


        #self.mgmt0, self.mgmt0_mask, self.mgmt1, self.mgmt1_mask = self.get_mgmt0_mgmt1_ip()
        self.get3part = self.get3part(self.mgmt0)
        #self.step.genInfo(" self mgmt0 ip = %s" % self.mgmt0)
        #self.step.genInfo(" self mgmt1 ip = %s" % self.mgmt1)       
        self.step.genInfo(" get3part = %s " % self.get3part)  
        
        self.MPLS_id = self.getGMS_intf_label_id(self.wan_labels[0])
        self.step.genInfo(" wan MPLS id = %s " % self.MPLS_id)

        ##################################################
        # wanX, lanX ports
        self.copper_intf10 = self.drive_data["all_copper_interface"]
        self.step.genInfo(" all copper interface names = %s" % self.copper_intf10)
        
        self.copper_intf20Mgmt = self.drive_data["all_copper_interface_and_mgmt0_mgmt1"]
        self.step.genInfo(" copper intf20Mgmt = %s" % self.copper_intf20Mgmt)
        self.copper_intf30Mgmt1 = self.drive_data["all_copper_interface_and_mgmt1"]
        self.step.genInfo(" copper intf30Mgmt1= %s" % self.copper_intf30Mgmt1)
        self.copper_intf40Mgmt0 = self.drive_data["all_copper_interface_and_mgmt0"]
        self.step.genInfo(" copper intf40Mgmt0= %s" % self.copper_intf40Mgmt0)
        
        for z in self.copper_intf10:
            m1 = re.search(r'^lan\d', z)
            #m1 = re.search(r'^twan%s' % z, a[z])
            if m1 != None:
                self.justlan.append(m1.group())
       
       
        for z in self.copper_intf10:
            m1 = re.search(r'^wan\d', z)
            if m1 != None:
                self.justwan.append(m1.group())   
        
        
        self.step.genInfo("final copper justwan = %s " % self.justwan)
        self.step.genInfo("final copper justlan = %s " % self.justlan)
        self.justwan_long = len(self.justwan)
        self.step.genInfo(" justwan_long = %s" % self.justwan_long)
        self.justlan_long = len(self.justlan)
        self.step.genInfo(" justlan_long = %s" % self.justlan_long)
        self.step.genInfo("final fiber onlytwan = %s " % self.onlytwan)
        self.step.genInfo("final fiber onlytlan = %s " % self.onlytlan)
        self.onlytwan_long = len(self.onlytwan)
        self.step.genInfo(" onlytwan_long = %s" % self.onlytwan_long)
        self.onlytlan_long = len(self.onlytlan)
        self.step.genInfo(" onlytlan_long = %s" % self.onlytlan_long)
        self.intf10_long = len(self.intf10)
        self.step.genInfo(" intf10_long = %s" % self.intf10_long)
        self.copper_intf10_long = len(self.copper_intf10)
        self.step.genInfo(" copper_intf10_long = %s" % self.copper_intf10_long)
        
        if self.intf10[0] == '' and self.intf10_long == 1:
            self.intf10=[]
        self.intf10_long = len(self.intf10)
        self.step.genInfo(" if is empty, reset intf10_long = %s" % self.intf10_long)
        
        if self.copper_intf10[0] == '' and self.copper_intf10_long == 1:
            self.copper_intf10=[]
        self.copper_intf10_long = len(self.copper_intf10)
        self.step.genInfo(" if is empty, reset copper_intf10_long = %s" % self.copper_intf10_long)
        
        #self.total_interface_1 = self.intf10+self.copper_intf10
        self.total_interface_1 = list(set(self.intf10+self.copper_intf10))
        self.step.genInfo("total_interface_1 = %s" % self.total_interface_1)
        if self.no_mgmt1 == "no":
            self.total_interface_1_mgmt1 = self.total_interface_1+["mgmt1"]
            self.step.genInfo("total_interface_1_mgmt1 = %s" % self.total_interface_1_mgmt1) 
          
        
        
        ###################################################
        

        
        out1 = applianceGetBySp(RestURL.SPPORTAL_CONFIG, self.sps[0])
        #self.step.genInfo(json.dumps(out1, indent=4))
        self.portal_account = out1["registration"]["account"]
        self.portal_key = out1["registration"]["key"]
        self.step.genInfo(" portal_account = %s" % self.portal_account)
        self.step.genInfo(" portal_key = %s" % self.portal_key)
        self.f1 = 0
        for a in range(20):
            if self.f1 == 0:
                out2 = applianceGetBySp(RestURL.GMS_REACHABILITY, self.sps[0])
                self.step.genInfo(json.dumps(out2, indent=4))
                for key in list(out2.keys()):
                    self.m100 = re.search('\d+\.\d+\.\d+\.\d+', key)
                    if self.m100 != None:
                        self.orch_ip = self.m100.group()
                        self.reach = out2[self.orch_ip]["webSocket"]
                        self.step.genInfo(" orchestrator ip = %s " % self.orch_ip)  
                        self.step.genInfo(" orchestrator reach = %s" % self.reach)     
                        self.f1 = 1                        
                        break
                    else:
                        time.sleep(10)
                        self.step.genInfo(" Not getting gms reachability info. ")
            else:
                break

        out1 = applianceGetBySp(RestURL.SPPORTAL_REGISTER, self.sps[0])    
        self.step.genInfo(" ===================== Portal Register ===================== ")
        self.step.genInfo(out1)
        
        #self.step.genInfo(" Check all the ports operation up and admin up.")
        #self.check_ports()
        
        self.mr = self.get_management_routes()
        self.step.genInfo(" ================ OUTPUT of DEFAULT MGMT0 ROUTE ============== ")
        self.step.genInfo(json.dumps(self.mr, indent=4))
            
        #self.gotit = self.check_default_Mgmt0_route(self.mr)
        #if len(self.gotit) != 0:
        #    self.step.genInfo(" ================ DEFAULT MGMT0 ROUTE ============== ")
        #    self.step.genInfo(json.dumps(self.gotit, indent=4))
        #    self.step.genInfo(" HAS DEFAULT MGMT0 ROUTE. ")
        #else:
        #    self.step.genInfo(" CAN NOT FIND DEFAULT MGMT0 ROUTE. ")
            #raise AssertionError(" CAN NOT FIND DEFAULT MGMT0 ROUTE. ")      


        #self.vr_names = ["cisco-3850N", "cisco-3850P", "cisco-nexus-9000", "arista-dcx7820"]
        #if len(self.vr_names) > 0:
        #    self.vrs = createSpecificVRInfo(self.vr_names)
        
        #self.vrs[0]['vr_sess'].execute("enable")
        #self.vrs[0]['vr_sess'].execute("terminal length 0")
        
        self.total_tlan = len(self.onlytlan)
        self.total_twan = len(self.onlytwan)
        self.total_lan = len(self.justlan)
        self.total_wan = len(self.justwan)
        
        self.step.genInfo("total_tlan = %s " % self.total_tlan)
        self.step.genInfo("total_twan = %s " % self.total_twan)
        self.step.genInfo("total_lan = %s " % self.total_lan)
        self.step.genInfo("total_wan = %s " % self.total_wan)
        
        self.switch_names = {}          
        self.total_connect_switch = self.drive_data["total_connect_switch"][0]
        self.total_connect_switch = int(self.total_connect_switch)
        self.step.genInfo("Total_connect_swith = %s" % self.total_connect_switch)
        self.addonetotal_switch = self.total_connect_switch + 1
        for x in range(1,self.addonetotal_switch):
            switchx = self.drive_data["total_connect_switch"][x]
            self.switch_names.update({"switch%s" % x : switchx})
            
        self.total_connect_switch_all = self.drive_data["total_connect_switch"]  
        self.total_connect_switch_all_len = len(self.total_connect_switch_all)
        self.step.genInfo(self.total_connect_switch_all)
        self.total_connect_switch_all_len_addone = self.total_connect_switch_all_len + 1
        
        
        for x in range(self.addonetotal_switch, self.total_connect_switch_all_len):
            #self.step.genInfo("x = %s" % x)
            y = x - self.total_connect_switch 
            #self.step.genInfo("y = %s" % y)
            whichside = self.drive_data["total_connect_switch"][x]
            self.step.genInfo("whichside = %s" % whichside)
            self.switch_names.update({"switch%s_side" % y : whichside})        
        
        self.step.genInfo(json.dumps(self.switch_names, indent=4)) 
        
        
        if len(self.drive_data["cisco-nexus-9000"]) > 1: 
            self.cisco_nexus_9000 = self.drive_data["cisco-nexus-9000"]        
            self.step.genInfo(self.drive_data["cisco-nexus-9000"])  
            self.cisco_nexus_9000_len = len(self.drive_data["cisco-nexus-9000"]) 
            self.step.genInfo(self.cisco_nexus_9000_len)            
            self.switch1_twan_appliance={}
            for x in range(0,self.cisco_nexus_9000_len,2):
                #self.step.genInfo("x = %s " % x)
                #self.step.genInfo(self.drive_data["cisco-nexus-9000"][x])
                y = x + 1
                #self.step.genInfo("y = %s " % y)
                #self.step.genInfo(self.drive_data["cisco-nexus-9000"][y])
                self.switch1_twan_appliance.update({self.drive_data["cisco-nexus-9000"][x] : self.drive_data["cisco-nexus-9000"][y]})
            self.step.genInfo(" =========== following is switch1_twan_appliance ===================== ")
            self.step.genInfo(json.dumps(self.switch1_twan_appliance, indent=4))
 
       
        if len(self.drive_data["arista-dcx7820"]) > 1:
            self.arista_dcx7820 = self.drive_data["arista-dcx7820"]
            self.step.genInfo(self.drive_data["arista-dcx7820"])
            self.arista_dcx7820_len = len(self.drive_data["arista-dcx7820"])
            self.switch2_tlan_appliance={}
            for x in range(0,self.arista_dcx7820_len,2):
                #self.step.genInfo("x = %s " % x)
                #self.step.genInfo(self.drive_data["arista-dcx7820"][x])
                y = x + 1
                #self.step.genInfo("y = %s " % y)
                #self.step.genInfo(self.drive_data["arista-dcx7820"][y])
                self.switch2_tlan_appliance.update({self.drive_data["arista-dcx7820"][x] : self.drive_data["arista-dcx7820"][y]})
            self.step.genInfo(" =============== following is switch2_tlan_appliance arista ============= ")
            self.step.genInfo(json.dumps(self.switch2_tlan_appliance, indent=4))
       
       
        if len(self.drive_data["cisco-3850P"]) > 1:
            self.cisco_3850P = self.drive_data["cisco-3850P"]
            self.step.genInfo(self.drive_data["cisco-3850P"])
            self.switch3_wan_appliance={}
            self.switch3_wan_appliance_len= len(self.drive_data["cisco-3850P"])
            for x in range(0,self.switch3_wan_appliance_len,2):
                self.step.genInfo("x = %s " % x)
                self.step.genInfo(self.drive_data["cisco-3850P"][x])
                y = x + 1
                self.step.genInfo("y = %s " % y)
                self.step.genInfo(self.drive_data["cisco-3850P"][y])
                self.switch3_wan_appliance.update({self.drive_data["cisco-3850P"][x] : self.drive_data["cisco-3850P"][y]})
           
            self.step.genInfo(" ============= following is switch3_wan_appliance ============= ")
            self.step.genInfo(json.dumps(self.switch3_wan_appliance, indent=4))

                
        #self.step.genInfo(len(self.drive_data["cisco-3850N"]))
        #self.step.genInfo(self.drive_data["cisco-3850N"])
        if len(self.drive_data["cisco-3850N"]) > 1:
            self.cisco_3850N = self.drive_data["cisco-3850N"]
            self.step.genInfo(self.drive_data["cisco-3850N"])
            self.switch4_lan_appliance={}
            self.switch4_lan_appliance_len= len(self.drive_data["cisco-3850N"])
            for x in range(0,self.switch4_lan_appliance_len,2):
                self.step.genInfo("x = %s " % x)
                self.step.genInfo(self.drive_data["cisco-3850N"][x])
                y = x + 1
                self.step.genInfo("y = %s " % y)
                self.step.genInfo(self.drive_data["cisco-3850N"][y])
                self.switch4_lan_appliance.update({self.drive_data["cisco-3850N"][x] : self.drive_data["cisco-3850N"][y]})
           
            self.step.genInfo(" ============= following is switch4_lan_appliance ============= ")
            self.step.genInfo(json.dumps(self.switch4_lan_appliance, indent=4))
        

        if len(self.drive_data["cisco-3850-4"]) > 1:
            self.cisco_3850_4 = self.drive_data["cisco-3850-4"]
            self.step.genInfo(self.drive_data["cisco-3850-4"])
            self.switch5_wan_appliance={}
            self.switch5_wan_appliance_len= len(self.drive_data["cisco-3850-4"])
            for x in range(0,self.switch5_wan_appliance_len,2):
                self.step.genInfo("x = %s " % x)
                self.step.genInfo(self.drive_data["cisco-3850-4"][x])
                y = x + 1
                self.step.genInfo("y = %s " % y)
                self.step.genInfo(self.drive_data["cisco-3850-4"][y])
                self.switch5_wan_appliance.update({self.drive_data["cisco-3850-4"][x] : self.drive_data["cisco-3850-4"][y]})
           
            self.step.genInfo(" ============= following is switch5_wan_appliance ============= ")
            self.step.genInfo(json.dumps(self.switch5_wan_appliance, indent=4))


        if len(self.drive_data["cisco-3850-5"]) > 1:
            self.cisco_3850_5 = self.drive_data["cisco-3850-5"]
            self.step.genInfo(self.drive_data["cisco-3850-5"])
            self.switch6_lan_appliance={}
            self.switch6_lan_appliance_len= len(self.drive_data["cisco-3850-5"])
            for x in range(0,self.switch6_lan_appliance_len,2):
                self.step.genInfo("x = %s " % x)
                self.step.genInfo(self.drive_data["cisco-3850-5"][x])
                y = x + 1
                self.step.genInfo("y = %s " % y)
                self.step.genInfo(self.drive_data["cisco-3850-5"][y])
                self.switch6_lan_appliance.update({self.drive_data["cisco-3850-5"][x] : self.drive_data["cisco-3850-5"][y]})
           
            self.step.genInfo(" ============= following is switch6_lan_appliance ============= ")
            self.step.genInfo(json.dumps(self.switch6_lan_appliance, indent=4))


        if len(self.drive_data["Aruba8325_Fiber_Wan"]) > 1:
            self.Aruba8325_Fiber_Wan = self.drive_data["Aruba8325_Fiber_Wan"]
            self.step.genInfo(self.drive_data["Aruba8325_Fiber_Wan"])
            self.switch7_wan_appliance={}
            self.switch7_wan_appliance_len= len(self.drive_data["Aruba8325_Fiber_Wan"])
            for x in range(0,self.switch7_wan_appliance_len,2):
                self.step.genInfo("x = %s " % x)
                self.step.genInfo(self.drive_data["Aruba8325_Fiber_Wan"][x])
                y = x + 1
                self.step.genInfo("y = %s " % y)
                self.step.genInfo(self.drive_data["Aruba8325_Fiber_Wan"][y])
                self.switch7_wan_appliance.update({self.drive_data["Aruba8325_Fiber_Wan"][x] : self.drive_data["Aruba8325_Fiber_Wan"][y]})
           
            self.step.genInfo(" ============= following is switch7_wan_appliance ============= ")
            self.step.genInfo(json.dumps(self.switch7_wan_appliance, indent=4))


        if len(self.drive_data["Aruba8325_Fiber_Lan"]) > 1:
            self.Aruba8325_Fiber_Lan = self.drive_data["Aruba8325_Fiber_Lan"]
            self.step.genInfo(self.drive_data["Aruba8325_Fiber_Lan"])
            self.switch8_lan_appliance={}
            self.switch8_lan_appliance_len= len(self.drive_data["Aruba8325_Fiber_Lan"])
            for x in range(0,self.switch8_lan_appliance_len,2):
                self.step.genInfo("x = %s " % x)
                self.step.genInfo(self.drive_data["Aruba8325_Fiber_Lan"][x])
                y = x + 1
                self.step.genInfo("y = %s " % y)
                self.step.genInfo(self.drive_data["Aruba8325_Fiber_Lan"][y])
                self.switch8_lan_appliance.update({self.drive_data["Aruba8325_Fiber_Lan"][x] : self.drive_data["Aruba8325_Fiber_Lan"][y]})
           
            self.step.genInfo(" ============= following is switch8_lan_appliance ============= ")
            self.step.genInfo(json.dumps(self.switch8_lan_appliance, indent=4))




        self.port_channel_name = "port-channel 1"  
        self.vlan_number = "2200"
        self.switch_vlan_ip = (lab_credentials.get('ip_2363'))
        self.app_vlan_ip = (lab_credentials.get('ip_2364'))
        self.app_vlan_ip_nexthop = (lab_credentials.get('ip_2363'))
        self.vlan_ipwith_0 = (lab_credentials.get('ip_2362'))
        self.port_channel1 = "port-channel 1"
              
        
        if os.environ['cleanup1'] == 'yes':
            self.step.genInfo(" *** no_system_route_rtr. *** ")
            self.no_system_route_rtr()
            self.step.genInfo(" *** detect_deploy_rtr. *** ")
            self.gotitA = self.detect_deploy_rtr()
            self.step.genInfo(" *** delete_appliance_LinkAggregation *** ")
            self.delete_appliance_LinkAggregation()
            #self.delete_internal_router_rtr()
            #self.step.genInfo(" *** all_rtr_there *** ")
            #self.all_rtr_there()
            self.restore_all_deploy_rtr_1()
            self.step.genInfo(" *** admin_up_interfaces *** ")
            self.admin_up_interfaces()
            
        
        #self.delete_net_interface_config()
        
        #self.findall = self.get_interfaceUI_binding()
        #self.check_interfaceUI_binding(self.findall)
        #self.check_internal_net_interface_config()
        
        #self.gotitA = self.detect_deploy_rtr()
        #self.step.genInfo(self.gotitA)
        
        #self.admin_up_interfaces()        
        #self.no_system_route_rtr()
        #self.delete_appliance_LinkAggregation()
        #self.all_rtr_there()
        #try:
        #    if len(self.gotitA) != 0: 
        #        self.recover_deploy_rtr(self.gotitA[0])
        #except:
        #    self.step.genInfo(" Every rtr is healthy. ")       

        ############################################
        # Clean UP
        if os.environ['cleanup2'] == 'yes':
            pass
            #self.Cleanup_appliances_switches()
            #self.gmsrest.removeApplyOverlay()
            #self.gmsrest.delOverlays()
            #self.Config_Overlay_Setting("ipsec_udp")

        if os.environ['IS10106Fiber'] == 'yes':
            self.is10106 = 'yes'
        else:
            self.is10106 = 'no'

        if os.environ['IS10108Fiber'] == 'yes':
        
            self.is10108 = 'yes'
        else:
            self.is10108 = 'no'

        self.step.genInfo("total_tlan = %s " % self.total_tlan)
        self.step.genInfo("total_twan = %s " % self.total_twan)
        self.step.genInfo("total_lan = %s " % self.total_lan)
        self.step.genInfo("total_wan = %s " % self.total_wan)
        self.step.genInfo("wan_list = %s" % self.wan_list)
        self.step.genInfo("wan_list_long = %s" % self.wan_list_long)
        self.step.genInfo("lan_list = %s" % self.lan_list)
        self.step.genInfo(" all copper interface names = %s" % self.copper_intf10)
        self.step.genInfo("copper_total_interface = %s" % self.copper_total_interface)

        self.step.genInfo("total_interface_1 = %s" % self.total_interface_1)
        self.step.genInfo(" if is empty, reset intf10_long = %s" % self.intf10_long)
        self.step.genInfo(" copper_intf10_long = %s" % self.copper_intf10_long)      
        self.step.genInfo("final fiber intf10 = %s " % self.intf10)
        self.step.genInfo("final fiber intf20Mgmt = %s " % self.intf20Mgmt)
        self.step.genInfo("final fiber intf30Mgmt1 = %s " % self.intf30Mgmt1)
        self.step.genInfo("final fiber intf40Mgmt0 = %s " % self.intf40Mgmt0)
        self.step.genInfo("final onlytwan = %s " % self.onlytwan)
        self.step.genInfo("final onlytlan = %s " % self.onlytlan)
        self.step.genInfo("final justwan = %s " % self.justwan)
        self.step.genInfo("final justlan = %s " % self.justlan)
        self.step.genInfo("final onlywan = %s " % self.onlywan)
        self.step.genInfo("final onlylan = %s " % self.onlylan)
        self.step.genInfo("final copper justwan = %s " % self.justwan)
        self.step.genInfo("final copper justlan = %s " % self.justlan)
        self.justwan_long = len(self.justwan)
        self.step.genInfo(" justwan_long = %s" % self.justwan_long)
        self.justlan_long = len(self.justlan)
        self.step.genInfo(" justlan_long = %s" % self.justlan_long)
        self.step.genInfo("final fiber onlytwan = %s " % self.onlytwan)
        self.step.genInfo("final fiber onlytlan = %s " % self.onlytlan)
        self.onlytwan_long = len(self.onlytwan)
        self.step.genInfo(" onlytwan_long = %s" % self.onlytwan_long)
        self.onlytlan_long = len(self.onlytlan)
        self.step.genInfo(" onlytlan_long = %s" % self.onlytlan_long)
        self.intf10_long = len(self.intf10)
        self.step.genInfo(" intf10_long = %s" % self.intf10_long)
        self.step.genInfo(" intf10 = %s" % self.intf10)
        self.copper_intf10_long = len(self.copper_intf10)
        self.step.genInfo(" copper_intf10_long = %s" % self.copper_intf10_long) 
        self.step.genInfo(" copper_intf10 = %s" % self.copper_intf10)        
        self.acl_name = "anyacl"
        self.ol_name = "test_ol_1"
        #self.up_Aruba_Wan_Lan_VLAN_interface()
        self.spsessions[0].execute("web apidocs enable")
        #self.Config_Transceiver_Interface_Speed()
        self.spsessions[0].execute("logging trap notice")
        self.spsessions[0].execute("logging local notice")
        self.step.genInfo("Before fail  ---- sp_names = %s" % self.sp_names) 
        self.netpk1 = self.gmsrest.getAppliancesNepk(self.sp_names[0])
        self.step.genInfo(" First Appliance NE = %s" % self.netpk1)
        self.netpk2 = self.gmsrest.getAppliancesNepk(self.sp_names[1])
        self.step.genInfo(" Second Appliance NE = %s" % self.netpk2)
        self.nepks_selected = [self.netpk1, self.netpk2]
        self.step.genInfo(" nepks_selected = %s" % self.nepks_selected)
        self.MPLS_id = self.get_MPLS1_id()
        self.spsessions[1].execute("system router %s ip %s label %s" % (self.appB_rtr, self.appB_ip, self.MPLS_id))
        time.sleep(3)
        self.spsessions[1].execute("no interface %s shutdown" % self.B_interface_with_tg)
        time.sleep(5)
        self.spsessions[1].execute("no interface %s shutdown" % self.B_interface_with_tg)
        time.sleep(5)
        self.spsessions[1].execute("no interface %s shutdown" % self.appB_interf)
        time.sleep(5)
        self.spsessions[1].execute("no interface %s shutdown" % self.appB_interf)
        time.sleep(5)
        self.delete_ALL_Overlay()

    def clean_wanSwitch_PassThrough(self):
        self.vr_names = self.wan_switch4
        if len(self.vr_names) > 0:
            self.vrs = createSpecificVRInfo(self.vr_names)
            time.sleep(10)
            self.vrs[0]['vr_sess'].flush()
            self.step.genInfo(" config t\n ")

        for a in self.onlylan:
            self.step.genInfo(" lan interface = %s" % a)
            for key,value in self.rtrDic2.items():
                if key == a:
                    lanswIP = value[2]
                    self.step.genInfo(" lan switch ip = %s" % lanswIP)
                    lanswIP_32 = lanswIP + '/32'
                    for b in self.onlywan:
                        self.step.genInfo(" nexthop wan interface = %s" % b)
                        for key1,value1 in self.rtrDic2.items():
                            if key1 == b:
                                wanIP = value1[1]
                                self.step.genInfo( " wan ip = %s" % wanIP)
                                self.step.genInfo(" config t\n ")
                                self.vrs[0]['vr_sess'].execute("config t\n")
                                self.vrs[0]['vr_sess'].execute("config t\n")
                                time.sleep(3)
                                self.step.genInfo(" no ip route %s %s\n" % (lanswIP_32,wanIP))
                                rt1 = self.vrs[0]['vr_sess'].execute("no ip route %s %s\n" % (lanswIP_32,wanIP))
                                time.sleep(3)
                                rt1 = self.vrs[0]['vr_sess'].execute("no ip route %s %s\n" % (lanswIP_32,wanIP))
        self.vrs[0]['vr_sess'].close()

    def clean_lanSwitch_PassThrough(self):
        self.vr_names = self.lan_switch4
        if len(self.vr_names) > 0:
            self.vrs = createSpecificVRInfo(self.vr_names)
            time.sleep(10)
            self.vrs[0]['vr_sess'].flush()
            self.step.genInfo(" config t\n ")

        for a in self.onlywan:
            self.step.genInfo(" wan interface = %s" % a)
            for key,value in self.rtrDic2.items():
                if key == a:
                    wanswIP = value[2]
                    self.step.genInfo(" wan switch ip = %s" % wanswIP)
                    wanswIP_32 = wanswIP + '/32'
                    for b in self.onlylan:
                        self.step.genInfo(" nexthop lan interface = %s" % b)
                        for key1,value1 in self.rtrDic2.items():
                            if key1 == b:
                                lanIP = value1[1]
                                self.step.genInfo( " lan ip = %s" % lanIP)
                                self.step.genInfo(" config t\n ")
                                self.vrs[0]['vr_sess'].execute("config t\n")
                                self.vrs[0]['vr_sess'].execute("config t\n")
                                time.sleep(3)
                                self.step.genInfo(" no ip route %s %s\n" % (wanswIP_32,lanIP))
                                rt1 = self.vrs[0]['vr_sess'].execute("no ip route %s %s\n" % (wanswIP_32,lanIP))
                                time.sleep(3)
                                rt1 = self.vrs[0]['vr_sess'].execute("no ip route %s %s\n" % (wanswIP_32,lanIP))
        self.vrs[0]['vr_sess'].close()

    def admin_DownUp_all_WAN_members_linkAggregation(self):
        self.step.genInfo(self.Bonding_multi_wan_ports)
        self.multi1 = self.drive_data["Bonding_multi_wan_ports"]
        self.step.genInfo(self.multi1)
        self.step.genInfo(self.multi1)
        for ab in self.multi1:
            self.spsessions[0].execute("interface %s shutdown" % ab)
            time.sleep(10)
        for ac in self.multi1:
            self.spsessions[0].execute("no interface %s shutdown" % ac)
            time.sleep(10)


    def appliance_interface_admin_action(self,x,action):
        if action == "down":
            self.spsessions[0].execute("interface %s shutdown" % x)
        else:
            self.spsessions[0].execute("no interface %s shutdown" % x)

    def delete_ALL_Overlay(self):
        configedOverlay = getGmsRestSession(GmsRestURL.GMS_OVERLAYS_CONFIG)
        self.step.genInfo(json.dumps(configedOverlay, indent=4))
        for ab in configedOverlay:
            for key,value in ab.items():
                if key == "id":
                    bio_id = value
                    self.step.genInfo(' bio_id = %s' % bio_id)
                    deleteGmsRestSession(GmsRestURL.GMS_OVERLAYS_CONFIG_ID % bio_id)



    def delete_Overlay(self,oname):
        configedOverlay = getGmsRestSession(GmsRestURL.GMS_OVERLAYS_CONFIG)
        if len(configedOverlay) != 0:
            self.step.genInfo(" configedOverlay = %s" % configedOverlay)
            for ab in configedOverlay:
                for key,value in ab.items():
                    if key == 'name':
                        if value == oname:
                            idx = configedOverlay.index(ab)
                            getit = configedOverlay[idx]
                            self.step.genInfo(" get idx = %s" % idx)
                            self.step.genInfo(" getit = %s" % getit)
                            break
                        else:
                            getit = None
            if getit != None:
                for key, value in getit.items():
                    if key == 'id':
                        bio_id = value
                        self.step.genInfo(' bio_id = %s' % bio_id)
                        deleteGmsRestSession(GmsRestURL.GMS_OVERLAYS_CONFIG_ID % bio_id)
            else:
                #bio_id = None
                self.step.genInfo(" Not find a1 BIO ")
        else:
            self.step.genInfo(" No BIO is configed ")
        


    def get_MPLS1_id(self):
        self.step.genInfo("wan_labels = %s" % self.wan_labels)
        self.step.genStep(" Get MPLS1 Wan Interface Label ID")
        self.wan_label_ID = getGmsRestSession(GmsRestURL.GMS_INTERFACELABELS_WAN)
        self.step.genInfo(" wan_label_ID = %s" % self.wan_label_ID)
        for key,value in self.wan_label_ID.items():
            for k1,v1 in value.items():
                if k1 == "name":
                    if v1 == self.wan_labels[0]:
                        self.MPLS_id = key
                        self.step.genInfo(" MPLS1 id = %s" % self.MPLS_id)
                        break
        return self.MPLS_id

    def Config_Port_Type(self,x):
        if x in self.rj45:
            self.spsessions[0].execute("interface %s port-type RJ45" % x)
            time.sleep(5)
            self.step.genInfo(" Config %s RJ45" % x)
        else:
            self.spsessions[0].execute("interface %s port-type SFP" % x)
            time.sleep(5)
            self.step.genInfo(" Config %s SFP" % x)


    def Config_Overlay_Setting(self,ModeSet):
        ModeSetList = ["udp","ipsec","gre","ipsec_udp"]
        self.MPLS_id = self.get_MPLS1_id()
        #ModeSet = "udp"
        overlaySetting = getGmsRestSession(GmsRestURL.GMS_OVERLAYS_MANAGER_SETTINGS)
        overlaySetting["settings"]["%s" % self.MPLS_id]["mode"] = ModeSet
        self.step.genInfo(json.dumps(overlaySetting, indent=4))
        postGmsRestSession(GmsRestURL.GMS_OVERLAYS_MANAGER_SETTINGS, overlaySetting)


    def deleteAssociateDUT(self):
        associate1 = getGmsRestSession(GmsRestURL.GMS_OVERLAYS_ASSOCIATION)
        self.step.genInfo(" configedOverlay = %s" % associate1)
        for key,value in associate1.items():
            for ab in value:
                if ab == self.netpk1:
                    #deleteGmsRestSession(GmsRestURL.GMS_OVERLAYS_CONFIG_OVERLAY_ID % self.ol_id)
                    deleteGmsRestSession(GmsRestURL.GMS_OVERLAYS_CONFIG_OVERLAY_ID % key)


    def shut_noShut(self):
        for ab in self.intf10:
            self.spsessions[0].execute("interface %s shut" % ab)
            time.sleep(3)
        for ac in self.intf10:
            self.spsessions[0].execute("no interface %s shut" % ac)
            time.sleep(5)



    def Config_Transceiver_Interface_Speed(self):
        #self.step.genStep("  *****************  ")
        self.step.genInfo("intf10 = %s" % self.intf10)
        #self.step.genStep("  *****************  ")
        for a in self.intf10:
            for key in self.tran_interf_speed_dic1.keys():
                if key == a:
                    self.step.genInfo(self.tran_interf_speed_dic1[key])
                    self.spsessions[0].execute(self.tran_interf_speed_dic1[key])
                    break    



    def StaticLinkAggregation_Multi_Ports_Config_Value(self,y,x):
        fair1 = applianceGetBySp(RestURL.LINK_AGGREGATION_STATE, self.sps[0])
        self.step.genInfo(json.dumps(fair1,indent=4))
        fair2 = fair1['%s' % y]['summary']['Channel group state']['%s' % y]
        self.getAnswer = []        
        
        for aa in fair2:
            for key,value in aa.items():
                if key == "Bonding mode":
                    self.getAnswer.append(value)
                elif key == "Number of ports":
                    self.getAnswer.append(value)
                elif key == "Link status":
                    self.getAnswer.append(value)
                elif key == "Channel group status":
                    self.getAnswer.append(value)
                else:
                    pass        

        self.step.genInfo("getAnswer = %s" % self.getAnswer)
       
        self.getAnswer1 = []
        for a1 in range(self.multi1_long):
            bwan_PLS = fair1["%s" % y]["summary"]["Port states"]["%s" % self.multi1[a1]][1]["Link status"]
            self.getAnswer1.append(bwan_PLS)
            self.step.genInfo(" %s bwan_PLS = %s" % (self.multi1[a1],bwan_PLS))
        return self.getAnswer, self.getAnswer1            


    def LACPLinkAggregation_Multi_Ports_Config_Value(self,y,x):
        fair1 = applianceGetBySp(RestURL.LINK_AGGREGATION_STATE, self.sps[0])
        self.step.genInfo(json.dumps(fair1,indent=4))
        fair2 = fair1['%s' % y]['summary']['Channel group state']['%s' % y]
        self.getAnswer = []
        
        for aa in fair2:
            for key,value in aa.items():
                if key == "Bonding mode":
                    self.getAnswer.append(value)
                elif key == "Number of ports":
                    self.getAnswer.append(value)
                elif key == "Link status":
                    self.getAnswer.append(value)
                elif key == "Channel group status":
                    self.getAnswer.append(value)
                else:
                    pass                
        
        self.portlinkstatus = []
        for a1 in range(self.multi1_long):
            bwan_PLS = fair1["%s" % y]["summary"]["Port states"]["%s" % self.multi1[a1]][1]["Link status"]
            self.portlinkstatus.append(bwan_PLS)
            self.step.genInfo(" %s bwan_PLS = %s" % (self.multi1[a1],bwan_PLS))

        self.lacplinkstatus = []
        for a2 in range(self.multi1_long):
            self.step.genInfo(" a2 value = %s" % a2)
            self.step.genInfo(" multi1[a2] value = %s" % self.multi1[a2])
            bwan_LACPS = fair1["%s" % y]["summary"]["Port states"]["%s" % self.multi1[a2]][2]["LACP status"]
            self.lacplinkstatus.append(bwan_LACPS)
            self.step.genInfo(" %s bwan_LACPS = %s" % (self.multi1[a1],bwan_LACPS))           
        return self.getAnswer, self.portlinkstatus, self.lacplinkstatus    


    def LinkAggregation_Config(self,y,x):
        LA = {"%s" % y:{"portlist":x,"mtu":"1500","mode":2,"lacpRate":"slow","lacpSystemPriority":65535,"lacpComment":""},"isforceDelete":True}
        return LA
        
    def LinkAggregation_LACP_Config(self,y,x):
        LA = {"%s" % y:{"portlist":x,"mtu":"1500","mode":2,"lacpRate":"slow","lacpSystemPriority":65535,"lacpComment":""},"isforceDelete":True}
        return LA    

    def find_same_speed_WAN_ports(self):
        speed = {}
        for a in self.onlywan:
            d1 = self.spsessions[0].execute("show interface %s brief" % a)
            self.step.genInfo(d1)
            m1 = re.search('Speed:\s+(.*)',d1)
            if m1 != None:
                #ans = m1.group(1)
                ans = m1.group(1).replace('\r','')
                ans = ans.replace('\s','')
                ans = ans.replace('\n','')
                speed.update({'%s' % a:ans})
                self.step.genInfo(json.dumps(speed, indent=4))
      
        duplicates = self.find_duplicate_values(speed)      
        self.step.genInfo(json.dumps(duplicates, indent=4)) 
        return duplicates


    def find_duplicate_values(self,input_dict):
        value_counts = defaultdict(list)
        for key, value in input_dict.items():
            value_counts[value].append(key)

        duplicates = {value: keys for value, keys in value_counts.items() if len(keys) > 1}
        return duplicates        


    def clean_routes_in_Fiber_Aruba_Lan_For_TG(self):
        self.vr_names = self.lan_switch4
        if len(self.vr_names) > 0:
            self.vrs = createSpecificVRInfo(self.vr_names)
        time.sleep(10)
        self.vrs[0]['vr_sess'].flush()
        out1 = self.vrs[0]['vr_sess'].execute("show ip route %s" % self.tg1_ipa_24)
        self.step.genInfo(" *************************  ")
        self.step.genInfo(out1)
        self.step.genInfo(" *************************  ")
        out3 = re.findall('Nexthop.*',out1)
        self.step.genInfo(out3)
        nexthop = []
        for a in out3:
            m1 = re.search('\d+\.\d+\.\d+\.\d+',a)
            if m1 != None:
                self.step.genInfo(m1.group())
                nexthop.append(m1.group())
                
        self.step.genInfo("   **** nexthop **** **** ")
        self.step.genInfo(nexthop) 
        rt1 = self.vrs[0]['vr_sess'].execute("config t\n")
        for a1 in nexthop:
            self.step.genInfo((("no ip route %s 255.255.255.0 %s\n")) % (self.tg1_ipa_24, a1))
            rt20 = self.vrs[0]['vr_sess'].execute("no ip route %s %s\n" % (self.tg1_ipa_24, a1))
            self.step.genInfo(rt20)        
        
        self.vrs[0]['vr_sess'].close()         
        
        for x2 in self.onlylan:
            rtrTga, ipTga, nhTga = self.get_rtr_ip_nexthop(x2)
            self.delete_static_32bit_Route_Fiber_Aruba_Lan(self.Atg1_interface[1],ipTga) 

        for x1 in self.onlywan:
            rtrDut,ipDut,nhDut = self.get_rtr_ip_nexthop(x1)
            self.delete_static_32bit_Route_Fiber_Aruba_Wan(self.Btg2_interface[1],ipDut)
        self.delete_static_32bit_Route_Fiber_Aruba_Wan(self.Atg1_interface[1],self.appB_ip)

        
    def clean_routes_in_Fiber_Aruba_Lan(self):
        All_ip = []
        for key in list(self.rtrDic1.keys()):
            All_ip.append(self.rtrDic1[key][1])
            
        #self.step.genInfo(All_ip)
        All_ip1 = All_ip.pop()
        self.step.genInfo(" all nexthop address ")
        self.step.genInfo(All_ip)
        
        All_nexthop = []
        for key in list(self.rtrDic1.keys()):
            All_nexthop.append(self.rtrDic1[key][0])
        self.step.genInfo(" all ip address ")            
        self.step.genInfo(All_nexthop)        
                
        self.vr_names = self.lan_switch4
        if len(self.vr_names) > 0:
            self.vrs = createSpecificVRInfo(self.vr_names)
        time.sleep(10)
        
        self.vrs[0]['vr_sess'].flush()
        rt1 = self.vrs[0]['vr_sess'].execute("config t\n") 
        for a1 in list(All_ip):
            rt20 = self.vrs[0]['vr_sess'].execute((("no ip route %s 255.255.255.255 %s\n")) % (self.tg1_ipa, a1))
            self.step.genInfo(rt20)
            time.sleep(2)
            rt30 = self.vrs[0]['vr_sess'].execute((("no ip route %s 255.255.255.255 %s\n")) % (a1, All_nexthop[-1]))
            self.step.genInfo(rt30)
            time.sleep(2)
        self.vrs[0]['vr_sess'].close()





    def clean_routes_in_Fiber_Aruba_Wan(self):
        All_ip = []
        for key in list(self.rtrDic1.keys()):
            All_ip.append(self.rtrDic1[key][0])
            
        self.step.genInfo(All_ip)
        All_ip1 = All_ip.pop()
        self.step.genInfo(All_ip)
        
        All_nexthop = []
        for key in list(self.rtrDic1.keys()):
            All_nexthop.append(self.rtrDic1[key][1])        
        self.step.genInfo(All_nexthop)        
                
        self.vr_names = self.wan_switch4
        if len(self.vr_names) > 0:
            self.vrs = createSpecificVRInfo(self.vr_names)
        time.sleep(10)
        
        self.vrs[0]['vr_sess'].flush()
        rt1 = self.vrs[0]['vr_sess'].execute("config t\n") 
        for a1 in list(All_ip):
            rt20 = self.vrs[0]['vr_sess'].execute((("no ip route %s 255.255.255.255 %s\n")) % (self.tg2_ipa, a1))
            self.step.genInfo(rt20)
            time.sleep(2)
            rt30 = self.vrs[0]['vr_sess'].execute((("no ip route %s 255.255.255.255 %s\n")) % (All_nexthop[-1], a1))
            self.step.genInfo(rt30)
            time.sleep(2)
        self.vrs[0]['vr_sess'].close()



    def delete_internal_router_rtr(self):
        self.step.genInfo(" rtr_number = %s" % self.rtr_number)
        for a1 in range(1,(int(self.rtr_number)+1)):
            self.spsessions[0].execute("internal set delete - /cn/tunneld/system/config/router/rtr%s" % a1)
        

    def restore_Fiber_Aruba_Wan_Port_Config(self):
        self.step.genInfo(" *** Restore Fiber Aruba Wan ports config *** ")
        self.step.genStep(" onlywan = %s" % self.onlywan)
        self.lagAll = 0
        for x1 in self.onlywan:
            self.step.genInfo(" restore x1 = %s" % x1)
            self.lagAll_A = self.recover_Aruba8325_Fiber_Wan_config_from_LAG_WITH_NO_LAGNUM(x1,self.lagAll)
            

    def restore_Fiber_Aruba_Lan_Port_Config(self):
        self.step.genInfo(" *** Restore Fiber Aruba Lan ports config *** ")
        self.lagAll = 0
        for x1 in self.onlylan:
            self.lagAll_A = self.recover_Aruba8325_Fiber_Lan_config_from_LAG_WITH_NO_LAGNUM(x1,self.lagAll)
            

    def up_Aruba_Wan_Lan_VLAN_interface(self):
        for x in self.onlywan:
            self.step.genStep(" Current interface = %s, get the interface vlan UP VLAN." % x)
            for key in list(self.Aruba8325_Fiber_Wan_vlan_dic1.keys()):
                if key == x:
                    self.switch1_interf = self.Aruba8325_Fiber_Wan_vlan_dic1[key][0]
                    self.vlan_num = self.Aruba8325_Fiber_Wan_vlan_dic1[key][1]
                    self.step.genInfo("The current interface UP Aruba Wan Lan VLAN = %s" % x)
                    self.step.genInfo("vlan number = %s" % self.vlan_num)
        
                    self.vr_names = self.wan_switch4
                    if len(self.vr_names) > 0:
                        self.vrs = createSpecificVRInfo(self.vr_names)
                    time.sleep(10)
                    self.vrs[0]['vr_sess'].flush()
                    self.rt1 = self.vrs[0]['vr_sess'].execute("config t\n")
                    self.vrs[0]['vr_sess'].execute("interface vlan %s\n" % self.vlan_num)
                    self.vrs[0]['vr_sess'].execute("no shutdown\n")            
                    self.vrs[0]['vr_sess'].close()

            
        for x in self.onlylan:
            for key in list(self.Aruba8325_Fiber_Lan_vlan_dic1.keys()):
                if key == x:
                    self.switch1_interf = self.Aruba8325_Fiber_Lan_vlan_dic1[key][0]
                    self.vlan_num = self.Aruba8325_Fiber_Lan_vlan_dic1[key][1]
                    self.step.genInfo("The current interface UP Aruba Wan Lan VLAN = %s" % x)
                    self.step.genInfo("vlan number = %s" % self.vlan_num)
        
                    self.vr_names = self.lan_switch4
                    if len(self.vr_names) > 0:
                        self.vrs = createSpecificVRInfo(self.vr_names)
                    time.sleep(10)
                    self.vrs[0]['vr_sess'].flush()
                    self.rt1 = self.vrs[0]['vr_sess'].execute("config t\n")
                    self.vrs[0]['vr_sess'].execute("interface vlan %s\n" % self.vlan_num)
                    self.vrs[0]['vr_sess'].execute("no shutdown\n")            
                    self.vrs[0]['vr_sess'].close()    

    def delete_appliance_static_route(self,nha):
        #rr1 = {"prefix": {}}
        #ret = appliancePostBySp(RestURL.STATIC_ROUTE_VRF, rr1, self.sps[0])
        self.step.genInfo("tg2_ipa_24 = %s" % self.tg2_ipa_24)
        self.step.genInfo("nha = %s" % nha)
        self.spsessions[0].execute("no subnet %s segment Default nexthop %s interface default" % (self.tg2_ipa_24,nha))
        
    def delete_appliance_static_route_1(self,nha):
        self.step.genInfo("tg2_ipa_24 = %s" % self.tg2_ipa_24)
        self.step.genInfo("nha = %s" % nha)
        self.spsessions[0].execute("subnet %s segment Default nexthop %s interface default" % (self.tg2_ipa_24,nha))
        self.spsessions[0].execute("no subnet %s segment Default nexthop %s interface default" % (self.tg2_ipa_24,nha))
        

    def recover_Aruba8325_Fiber_Wan_config_from_LAG_WITH_NO_LAGNUM(self,x,lag_All):
        #self.lagAll = lag_All
        for key in list(self.Aruba8325_Fiber_Wan_vlan_config_dic1.keys()):
            if key == x:
                self.switch1_interf = self.Aruba8325_Fiber_Wan_vlan_config_dic1[key][0]
                self.configLines = self.Aruba8325_Fiber_Wan_vlan_config_dic1[key][1::]
                self.lastline = self.Aruba8325_Fiber_Wan_vlan_config_dic1[key][-1]
                self.step.genInfo("The current interface = %s" % x)
                self.step.genInfo("Config Lines = %s" % self.configLines)
                self.step.genInfo("Last Line = %s" % self.lastline)
    
        self.vr_names = self.wan_switch4
        if len(self.vr_names) > 0:
            self.vrs = createSpecificVRInfo(self.vr_names)
        time.sleep(10)
        self.rt1 = self.vrs[0]['vr_sess'].execute("show run interface %s\n" % self.switch1_interf)
        self.step.genInfo(self.rt1)
        self.m1 = re.search('lag (\d+)',self.rt1)
        if self.m1 != None:
            self.step.genInfo(self.m1.group())
            #lag_All.append(self.m1.group())
            self.lag_num = self.m1.group(1)
            self.step.genInfo("INside recover with no lagnum whole match %s" % lag_All)
            self.step.genInfo("INside recover with no lagnum %s" % self.lag_num)
            self.recover_Aruba8325_Fiber_Wan_config_from_LAG(x, self.lag_num)
            self.delete_Static_LAG_Fiber_Aruba_Wan(self.lag_num)
        else:
            self.recover_Aruba8325_Fiber_Wan_config_from_LAG(x, lag_All)
            self.delete_Static_LAG_Fiber_Aruba_Wan(lag_All) 
            
        return lag_All    
            

    def recover_Aruba8325_Fiber_Lan_config_from_LAG_WITH_NO_LAGNUM(self,x,lag_All):
        #self.lagAll = lag_All
        for key in list(self.Aruba8325_Fiber_Lan_vlan_config_dic1.keys()):
            if key == x:
                self.switch1_interf = self.Aruba8325_Fiber_Lan_vlan_config_dic1[key][0]
                self.configLines = self.Aruba8325_Fiber_Lan_vlan_config_dic1[key][1::]
                self.lastline = self.Aruba8325_Fiber_Lan_vlan_config_dic1[key][-1]
                self.step.genInfo("The current interface = %s" % x)
                self.step.genInfo("Config Lines = %s" % self.configLines)
                self.step.genInfo("Last Line = %s" % self.lastline)
    
        self.vr_names = self.lan_switch4
        if len(self.vr_names) > 0:
            self.vrs = createSpecificVRInfo(self.vr_names)
        time.sleep(10)
        self.rt1 = self.vrs[0]['vr_sess'].execute("show run interface %s\n" % self.switch1_interf)
        self.step.genInfo(self.rt1)
        self.m1 = re.search('lag (\d+)',self.rt1)
        if self.m1 != None:
            self.step.genInfo(self.m1.group())
            #lag_All.append(self.m1.group())
            self.lag_num = self.m1.group(1)
            self.step.genInfo("INside recover with no lagnum whole match %s" % lag_All)
            self.step.genInfo("INside recover with no lagnum %s" % self.lag_num)
            self.recover_Aruba8325_Fiber_Lan_config_from_LAG(x, self.lag_num)
            self.delete_Static_LAG_Fiber_Aruba_Lan(self.lag_num)
        else:
            self.recover_Aruba8325_Fiber_Lan_config_from_LAG(x, lag_All)
            self.delete_Static_LAG_Fiber_Aruba_Lan(lag_All) 
            
        return lag_All    
        
        
    def Fiber_Aruba_LAN_Interface_admin_action(self, x, action1):
        self.m1 = re.search('lag', x)
        self.m2 = re.search('vlan', x)
        if self.m1 == None and self.m2 == None:
            self.m3 = re.search('lan',x)
            if self.m3 != None:
                for key in list(self.switch8_lan_appliance.keys()):
                    if key == x:
                        self.switch1_interf = self.switch8_lan_appliance[key]
                self.step.genStep(" Following Appliance and Switch1. ")
                self.step.genInfo(" Appliance interface = %s " % x)
                self.step.genInfo(" Switch1 interface = %s " % self.switch1_interf)
            else:
                self.switch1_interf = x

            self.vr_names = self.lan_switch4
            if len(self.vr_names) > 0:
                self.vrs = createSpecificVRInfo(self.vr_names)
            time.sleep(10)
            self.vrs[0]['vr_sess'].flush()
            rt1 = self.vrs[0]['vr_sess'].execute("config t\n")
            self.step.genInfo(rt1)
            rt1 = self.vrs[0]['vr_sess'].execute("interface %s\n" % self.switch1_interf)
            self.step.genInfo(rt1)
            rt1 = self.vrs[0]['vr_sess'].execute("%s\n" % action1)
            self.step.genInfo(rt1)
            self.vrs[0]['vr_sess'].close()
        elif self.m1 != None:
            self.step.genStep(" Action %s The LAG %s" % (action1,x))
            self.step.genStep(" The LAG = %s" % x)
            self.vr_names = self.lan_switch4
            if len(self.vr_names) > 0:
                self.vrs = createSpecificVRInfo(self.vr_names)
            time.sleep(10)
            self.vrs[0]['vr_sess'].flush()
            rt1 = self.vrs[0]['vr_sess'].execute("config t\n")
            self.step.genInfo(rt1)
            rt2 = self.vrs[0]['vr_sess'].execute("interface %s\n" % x)
            self.step.genInfo(rt2)
            rt3 = self.vrs[0]['vr_sess'].execute("%s\n" % action1)
            self.step.genInfo(rt3)
            self.vrs[0]['vr_sess'].close()
        elif self.m2 != None:
            self.step.genStep(" Action %s The VLAN %s" % (action1,x))
            self.step.genStep(" The VLAN = %s" % x)
            self.vr_names = self.lan_switch4
            if len(self.vr_names) > 0:
                self.vrs = createSpecificVRInfo(self.vr_names)
            time.sleep(10)
            self.vrs[0]['vr_sess'].flush()
            rt1 = self.vrs[0]['vr_sess'].execute("config t\n")
            self.step.genInfo(rt1)
            rt2 = self.vrs[0]['vr_sess'].execute("interface %s\n" % x)
            self.step.genInfo(rt2)
            rt3 = self.vrs[0]['vr_sess'].execute("%s\n" % action1)
            self.step.genInfo(rt3)
            self.vrs[0]['vr_sess'].close()
        else:
            self.step.genStep(" Action %s interface %s" % (action1,x))
            self.vr_names = self.lan_switch4
            if len(self.vr_names) > 0:
                self.vrs = createSpecificVRInfo(self.vr_names)
            time.sleep(10)
            self.vrs[0]['vr_sess'].flush()
            rt1 = self.vrs[0]['vr_sess'].execute("config t\n")
            self.step.genInfo(rt1)
            rt2 = self.vrs[0]['vr_sess'].execute("interface %s\n" % x)
            self.step.genInfo(rt2)
            rt3 = self.vrs[0]['vr_sess'].execute("%s\n" % action1)
            self.step.genInfo(rt3)
            self.vrs[0]['vr_sess'].close()
            


    def Fiber_Aruba_Interface_admin_action(self, x, action1):
        self.m1 = re.search('lag', x)
        self.m2 = re.search('vlan', x)
        if self.m1 == None and self.m2 == None:
            self.m3 = re.search('wan',x)
            if self.m3 != None:
                for key in list(self.switch7_wan_appliance.keys()):
                    if key == x:
                        self.switch1_interf = self.switch7_wan_appliance[key]
                self.step.genStep(" Following Appliance and Switch1. ")
                self.step.genInfo(" Appliance interface = %s " % x)
                self.step.genInfo(" Switch1 interface = %s " % self.switch1_interf)     
            else:
                self.switch1_interf = x

            self.vr_names = self.wan_switch4
            if len(self.vr_names) > 0:
                self.vrs = createSpecificVRInfo(self.vr_names)   
            time.sleep(10)                
            self.vrs[0]['vr_sess'].flush() 
            rt1 = self.vrs[0]['vr_sess'].execute("config t\n")  
            self.step.genInfo(rt1)
            rt1 = self.vrs[0]['vr_sess'].execute("interface %s\n" % self.switch1_interf)
            self.step.genInfo(rt1)
            rt1 = self.vrs[0]['vr_sess'].execute("%s\n" % action1)
            self.step.genInfo(rt1)
            self.vrs[0]['vr_sess'].close()
        elif self.m1 != None:
            self.step.genStep(" Action %s The LAG %s" % (action1,x))
            self.step.genStep(" The LAG = %s" % x)            
            self.vr_names = self.wan_switch4
            if len(self.vr_names) > 0:
                self.vrs = createSpecificVRInfo(self.vr_names)   
            time.sleep(10)                
            self.vrs[0]['vr_sess'].flush() 
            rt1 = self.vrs[0]['vr_sess'].execute("config t\n")  
            self.step.genInfo(rt1)
            rt2 = self.vrs[0]['vr_sess'].execute("interface %s\n" % x)
            self.step.genInfo(rt2)
            rt3 = self.vrs[0]['vr_sess'].execute("%s\n" % action1)
            self.step.genInfo(rt3)
            self.vrs[0]['vr_sess'].close()        
        elif self.m2 != None:
            self.step.genStep(" Action %s The interface %s" % (action1,x))
            self.vr_names = self.wan_switch4
            if len(self.vr_names) > 0:
                self.vrs = createSpecificVRInfo(self.vr_names)            
            time.sleep(10)
            self.vrs[0]['vr_sess'].flush()
            rt1 = self.vrs[0]['vr_sess'].execute("config t\n")
            self.step.genInfo(rt1)
            rt2 = self.vrs[0]['vr_sess'].execute("interface %s\n" % x)
            self.step.genInfo(rt2)
            rt3 = self.vrs[0]['vr_sess'].execute("%s\n" % action1)
            self.step.genInfo(rt3)
            self.vrs[0]['vr_sess'].close()
        else:
            self.step.genStep(" Action %s The VLAN %s" % (action1,x))
            self.step.genStep(" The VLAN = %s" % x)
            self.vr_names = self.wan_switch4
            if len(self.vr_names) > 0:
                self.vrs = createSpecificVRInfo(self.vr_names)
            time.sleep(10)
            self.vrs[0]['vr_sess'].flush()
            rt1 = self.vrs[0]['vr_sess'].execute("config t\n")
            self.step.genInfo(rt1)
            rt2 = self.vrs[0]['vr_sess'].execute("interface %s\n" % x)
            self.step.genInfo(rt2)
            rt3 = self.vrs[0]['vr_sess'].execute("%s\n" % action1)
            self.step.genInfo(rt3)
            self.vrs[0]['vr_sess'].close()



    def recover_Aruba8325_Fiber_Lan_config_from_LAG(self,x,lagNum):
        self.vr_names = self.lan_switch4
        if len(self.vr_names) > 0:
            self.vrs = createSpecificVRInfo(self.vr_names)
        time.sleep(10)
    
        #find the l3switch interface and vlan config on
        for key in list(self.Aruba8325_Fiber_Lan_vlan_config_dic1.keys()):
            if key == x:
                self.switch1_interf = self.Aruba8325_Fiber_Lan_vlan_config_dic1[key][0]
                self.configLines = self.Aruba8325_Fiber_Lan_vlan_config_dic1[key][1::]
                self.lastline = self.Aruba8325_Fiber_Lan_vlan_config_dic1[key][-1]
                self.step.genInfo("The current interface = %s" % x)
                self.step.genInfo("Config Lines = %s" % self.configLines)
                self.step.genInfo("Last Line = %s" % self.lastline)
                
                self.m1 = re.search('vlan trunk allowed (.*)', self.lastline)
                if self.m1 != None:
                    self.lastline_1 = self.m1.group(1).replace(" ", ",")
                    self.step.genInfo(self.lastline_1)
                    self.lastline_2 = 'vlan trunk allowed '+self.lastline_1
                    self.step.genInfo(self.lastline_2)
                    self.lastline_del_vlan2200 = 'vlan trunk allowed '+self.lastline_1+','+self.vlan_number
        self.vrs[0]['vr_sess'].flush()
        self.vrs[0]['vr_sess'].execute("config t\n")
        self.vrs[0]['vr_sess'].execute("interface %s\n" % self.switch1_interf)
        self.vrs[0]['vr_sess'].execute("no lag %s\n" % lagNum)
        self.vrs[0]['vr_sess'].execute("no routing\n")
        for y in self.configLines:
            self.vrs[0]['vr_sess'].execute("%s\n" % y)
        self.vrs[0]['vr_sess'].execute("%s\n" % self.lastline_2)    
        self.vrs[0]['vr_sess'].execute("no shutdown\n")    
        self.vrs[0]['vr_sess'].close()    
           

    def config_Aruba_Fiber_Lan_Vlan_on_Port(self,x):
        self.vr_names = self.lan_switch4
        if len(self.vr_names) > 0:
            self.vrs = createSpecificVRInfo(self.vr_names)
        time.sleep(10)
    
        #find the l3switch interface and vlan config on
        for key in list(self.Aruba8325_Fiber_Lan_vlan_config_dic1.keys()):
            if key == x:
                self.switch1_interf = self.Aruba8325_Fiber_Lan_vlan_config_dic1[key][0]
                self.configLines = self.Aruba8325_Fiber_Lan_vlan_config_dic1[key][1::]
                self.lastline = self.Aruba8325_Fiber_Lan_vlan_config_dic1[key][-1]
                self.step.genInfo("The current interface = %s" % x)
                self.step.genInfo("Config Lines = %s" % self.configLines)
                self.step.genInfo("Last Line = %s" % self.lastline)
                #self.step.genInfo("vlan_num = %s" % self.vlan_num)
                self.m1 = re.search('vlan trunk allowed (.*)', self.lastline)
                if self.m1 != None:
                    self.lastline_1 = self.m1.group(1).replace(" ", ",")
                    self.step.genInfo(self.lastline_1)
                    self.lastline_2 = 'vlan trunk allowed '+self.lastline_1
                    self.step.genInfo(self.lastline_2)
                    #self.lastline_del_vlan2200 = 'vlan trunk allowed '+self.lastline_1+','+self.vlan_num
        self.vrs[0]['vr_sess'].flush()
        self.vrs[0]['vr_sess'].execute("config t\n")
        self.vrs[0]['vr_sess'].execute("interface %s\n" % self.switch1_interf)
        #self.vrs[0]['vr_sess'].execute("no lag %s\n" % lagNum)
        self.vrs[0]['vr_sess'].execute("no routing\n")
        self.vrs[0]['vr_sess'].execute("no vlan trunk native\n")
        #for y in self.configLines:
        #    self.vrs[0]['vr_sess'].execute("%s\n" % y)
        self.vrs[0]['vr_sess'].execute("%s\n" % self.lastline_2)    
        self.vrs[0]['vr_sess'].execute("no shutdown\n")    
        self.vrs[0]['vr_sess'].close()    
           




    def recover_Aruba8325_Fiber_Wan_config_from_LAG(self,x,lagNum):
        self.vr_names = self.wan_switch4
        if len(self.vr_names) > 0:
            self.vrs = createSpecificVRInfo(self.vr_names)
        time.sleep(10)
    
        #find the l3switch interface and vlan config on
        for key in list(self.Aruba8325_Fiber_Wan_vlan_config_dic1.keys()):
            if key == x:
                self.switch1_interf = self.Aruba8325_Fiber_Wan_vlan_config_dic1[key][0]
                self.configLines = self.Aruba8325_Fiber_Wan_vlan_config_dic1[key][1::]
                self.lastline = self.Aruba8325_Fiber_Wan_vlan_config_dic1[key][-1]
                self.step.genInfo("The current interface = %s" % x)
                self.step.genInfo("Config Lines = %s" % self.configLines)
                self.step.genInfo("Last Line = %s" % self.lastline)
                
                self.m1 = re.search('vlan trunk allowed (.*)', self.lastline)
                if self.m1 != None:
                    self.lastline_1 = self.m1.group(1).replace(" ", ",")
                    self.step.genInfo(self.lastline_1)
                    self.lastline_2 = 'vlan trunk allowed '+self.lastline_1
                    self.step.genInfo(self.lastline_2)                
                    self.lastline_del_vlan2200 = 'vlan trunk allowed '+self.lastline_1+','+self.vlan_number
        self.vrs[0]['vr_sess'].flush()
        self.vrs[0]['vr_sess'].execute("config t\n") 
        self.vrs[0]['vr_sess'].execute("interface %s\n" % self.switch1_interf)
        self.vrs[0]['vr_sess'].execute("no lag %s\n" % lagNum)
        self.vrs[0]['vr_sess'].execute("no routing\n")
        for y in self.configLines:
            self.vrs[0]['vr_sess'].execute("%s\n" % y)
        self.vrs[0]['vr_sess'].execute("%s\n" % self.lastline_2)    
        self.vrs[0]['vr_sess'].execute("no shutdown\n")    
        self.vrs[0]['vr_sess'].close()              


    def config_Aruba_Fiber_Wan_Vlan_on_Port(self,x):
        self.vr_names = self.wan_switch4
        if len(self.vr_names) > 0:
            self.vrs = createSpecificVRInfo(self.vr_names)
        time.sleep(10)
    
        #find the l3switch interface and vlan config on
        for key in list(self.Aruba8325_Fiber_Wan_vlan_config_dic1.keys()):
            if key == x:
                self.switch1_interf = self.Aruba8325_Fiber_Wan_vlan_config_dic1[key][0]
                self.configLines = self.Aruba8325_Fiber_Wan_vlan_config_dic1[key][1::]
                self.lastline = self.Aruba8325_Fiber_Wan_vlan_config_dic1[key][-1]
                self.step.genInfo("The current interface = %s" % x)
                self.step.genInfo("Config Lines = %s" % self.configLines)
                self.step.genInfo("Last Line = %s" % self.lastline)
                
                self.m1 = re.search('vlan trunk allowed (.*)', self.lastline)
                if self.m1 != None:
                    self.lastline_1 = self.m1.group(1).replace(" ", ",")
                    self.step.genInfo("lastline1 = %s" % self.lastline_1)
                    self.lastline_2 = 'vlan trunk allowed '+self.lastline_1
                    self.step.genInfo("lastline2 = %s" % self.lastline_2)                
                    #self.lastline_del_vlan2200 = 'vlan trunk allowed '+self.lastline_1+','+self.vlan_number
        self.vrs[0]['vr_sess'].flush()
        rt1 = self.vrs[0]['vr_sess'].execute("config t\n") 
        self.step.genInfo(rt1)
        rt1 = self.vrs[0]['vr_sess'].execute("interface %s\n" % self.switch1_interf)
        self.step.genInfo(rt1)
        #self.vrs[0]['vr_sess'].execute("no lag %s\n" % lagNum)
        rt1 = self.vrs[0]['vr_sess'].execute("no routing\n")
        self.step.genInfo(rt1)
        rt1 = self.vrs[0]['vr_sess'].execute("no vlan trunk native\n")
        self.step.genInfo(rt1)
        #rt1 = self.vrs[0]['vr_sess'].execute("vlan trunk allowed 116,1016,2016\n")
        #self.step.genInfo(rt1)
        
        #for y in self.configLines:
        #    self.vrs[0]['vr_sess'].execute("%s\n" % y)
        rt2 = self.vrs[0]['vr_sess'].execute("%s\n" % self.lastline_2)    
        self.step.genInfo(rt2)
        rt1 = self.vrs[0]['vr_sess'].execute("no shutdown\n") 
        self.step.genInfo(rt1)        
        self.vrs[0]['vr_sess'].close()



    def create_Fiber_Aruba_Lan_LagNum(self):
        for z in range(5):
            self.lagnum = random.randint(1,256) 
            self.step.genInfo(self.lagnum)
            self.lagnum1 = "lag"+str(self.lagnum)
            self.vr_names = self.lan_switch4
            if len(self.vr_names) > 0:
                self.vrs_wan0 = createSpecificVRInfo(self.vr_names)   
                time.sleep(15)  
            self.vrs_wan0[0]['vr_sess'].flush()
            rt1 = self.vrs_wan0[0]['vr_sess'].execute("show lacp aggregation %s\n" % self.lagnum1)
            self.step.genInfo(rt1)
            self.m1 = re.search('Invalid input', rt1)
            if self.m1 != None:
                self.step.genInfo(" LAG Num doesn't exist, so you can use it")
                z = 5
                break
            self.vrs_wan0[0]['vr_sess'].close()
        return self.lagnum        



    def create_Fiber_Aruba_Wan_LagNum(self):
        
        for z in range(7):
            self.lagnum = random.randint(1,256) 
            self.step.genInfo(self.lagnum)
            self.lagnum1 = "lag"+str(self.lagnum)
            self.vr_names = self.wan_switch4
            if len(self.vr_names) > 0:
                self.vrs_wan0 = createSpecificVRInfo(self.vr_names)   
                time.sleep(15)  
            self.vrs_wan0[0]['vr_sess'].flush()
            rt1 = self.vrs_wan0[0]['vr_sess'].execute("show lacp aggregation %s\n" % self.lagnum1)
            self.step.genInfo(rt1)
            self.m1 = re.search('Invalid input', rt1)
            if self.m1 != None:
                self.step.genInfo(" LAG Num doesn't exist, so you can use it")
                z = 4
                break
            self.vrs_wan0[0]['vr_sess'].close()
        if z > 4:
            raise AssertionError(" Can not find lag numb that is available. Tried 5 times already.")
        return self.lagnum        
    

    def config_LACP_LAG_Fiber_Aruba_Wan(self,lagNum,x,mode1,speed1):
        for key in list(self.Aruba8325_Fiber_Wan_vlan_dic1.keys()):
            if key == x:
                self.switch1_interf = self.Aruba8325_Fiber_Wan_vlan_dic1[key][0]
                self.vlan_num = self.Aruba8325_Fiber_Wan_vlan_dic1[key][1]
                self.step.genInfo("The current interface = %s" % x)
                self.step.genInfo(" vlan number = %s" % self.vlan_num)

        self.step.genInfo(self.wan_switch4)
        self.vr_names = self.wan_switch4
        if len(self.vr_names) > 0:
            self.vrs_wan0 = createSpecificVRInfo(self.vr_names)
            time.sleep(15)

        self.vrs_wan0[0]['vr_sess'].flush()
        rt1 = self.vrs_wan0[0]['vr_sess'].execute("config t\n")
        self.step.genInfo(rt1)
        rt1 = self.vrs_wan0[0]['vr_sess'].execute("interface lag %s\n" % lagNum)
        self.step.genInfo(rt1)
        rt19 = self.vrs_wan0[0]['vr_sess'].execute("no shutdown\n")
        self.step.genInfo(rt19)
        rt19 = self.vrs_wan0[0]['vr_sess'].execute("no routing\n")
        self.step.genInfo(rt19)
        rt19 = self.vrs_wan0[0]['vr_sess'].execute("vlan trunk native %s\n" % self.vlan_num)
        self.step.genInfo(rt19)
        rt19 = self.vrs_wan0[0]['vr_sess'].execute("lacp mode %s\n" % mode1)
        self.step.genInfo(rt19)
        rt19 = self.vrs_wan0[0]['vr_sess'].execute("lacp rate %s\n" % speed1)
        self.step.genInfo(rt19)
        rt20 = self.vrs_wan0[0]['vr_sess'].execute("no shutdown\n")
        self.step.genInfo(rt20)

        rt20 = self.vrs_wan0[0]['vr_sess'].execute("interface %s\n" % self.switch1_interf)
        self.step.genInfo(rt20)
        rt20 = self.vrs_wan0[0]['vr_sess'].execute("no routing\n")
        self.step.genInfo(rt20)
        rt20 = self.vrs_wan0[0]['vr_sess'].execute("lag %s\n" % lagNum)
        self.step.genInfo(rt20)
        rt20 = self.vrs_wan0[0]['vr_sess'].execute("no shutdown\n")
        self.step.genInfo(rt20)
        self.vrs_wan0[0]['vr_sess'].close()
            

    def config_LACP_VLAN_LAG_Fiber_Aruba_Wan(self,lagNum,x,mode1,speed1):
        for key in list(self.Aruba8325_Fiber_Wan_vlan_dic1.keys()):
            if key == x:
                self.switch1_interf = self.Aruba8325_Fiber_Wan_vlan_dic1[key][0]
                self.vlan_num = self.Aruba8325_Fiber_Wan_vlan_dic1[key][1]
                self.step.genInfo("The current interface = %s" % x)
                self.step.genInfo(" vlan number = %s" % self.vlan_num)
    
        self.step.genInfo(self.wan_switch4)
        self.vr_names = self.wan_switch4
        if len(self.vr_names) > 0:
            self.vrs_wan0 = createSpecificVRInfo(self.vr_names)   
            time.sleep(15)  
        
        self.vrs_wan0[0]['vr_sess'].flush()
        rt1 = self.vrs_wan0[0]['vr_sess'].execute("config t\n")
        self.step.genInfo(rt1)
        time.sleep(3)
        rt1 = self.vrs_wan0[0]['vr_sess'].execute("interface lag %s\n" % lagNum)
        self.step.genInfo(rt1)
        time.sleep(3)
        rt19 = self.vrs_wan0[0]['vr_sess'].execute("no shutdown\n")  
        self.step.genInfo(rt19)
        time.sleep(3)
        rt19 = self.vrs_wan0[0]['vr_sess'].execute("no routing\n")  
        self.step.genInfo(rt19)
        time.sleep(3)
        rt19 = self.vrs_wan0[0]['vr_sess'].execute("vlan trunk allow %s\n" % self.vlan_num)  
        self.step.genInfo(rt19)
        time.sleep(3)
        rt19 = self.vrs_wan0[0]['vr_sess'].execute("lacp mode %s\n" % mode1)  
        self.step.genInfo(rt19)
        time.sleep(3)
        rt19 = self.vrs_wan0[0]['vr_sess'].execute("lacp rate %s\n" % speed1)  
        self.step.genInfo(rt19)
        time.sleep(3)
        rt20 = self.vrs_wan0[0]['vr_sess'].execute("no shutdown\n")  
        self.step.genInfo(rt20)
        time.sleep(3)
        rt20 = self.vrs_wan0[0]['vr_sess'].execute("interface %s\n" % self.switch1_interf)  
        self.step.genInfo(rt20)
        time.sleep(3)
        rt20 = self.vrs_wan0[0]['vr_sess'].execute("no routing\n")  
        self.step.genInfo(rt20)
        time.sleep(3)
        rt20 = self.vrs_wan0[0]['vr_sess'].execute("lag %s\n" % lagNum)  
        self.step.genInfo(rt20)
        time.sleep(3)
        rt20 = self.vrs_wan0[0]['vr_sess'].execute("no shutdown\n")  
        self.step.genInfo(rt20)
        time.sleep(3)
        self.vrs_wan0[0]['vr_sess'].close()        


    def config_Aruba8325_Fiber_WAN_LAG_LACP_VLAN(self,lagNum,vlan_num,mode1,speed1):
        self.step.genInfo(self.wan_switch4)
        self.vr_names = self.wan_switch4
        if len(self.vr_names) > 0:
            self.vrs_wan0 = createSpecificVRInfo(self.vr_names)
            time.sleep(15)

        self.vrs_wan0[0]['vr_sess'].flush()
        rt1 = self.vrs_wan0[0]['vr_sess'].execute("config t\n")
        self.step.genInfo(rt1)
        time.sleep(3)
        rt1 = self.vrs_wan0[0]['vr_sess'].execute("interface lag %s\n" % lagNum)
        self.step.genInfo(rt1)
        time.sleep(3)
        rt19 = self.vrs_wan0[0]['vr_sess'].execute("no shutdown\n")
        self.step.genInfo(rt19)
        time.sleep(3)
        rt19 = self.vrs_wan0[0]['vr_sess'].execute("no routing\n")
        self.step.genInfo(rt19)
        time.sleep(3)
        rt19 = self.vrs_wan0[0]['vr_sess'].execute("vlan trunk allow %s\n" % vlan_num)
        self.step.genInfo(rt19)
        time.sleep(3)
        rt19 = self.vrs_wan0[0]['vr_sess'].execute("lacp mode %s\n" % mode1)
        self.step.genInfo(rt19)
        time.sleep(3)
        rt19 = self.vrs_wan0[0]['vr_sess'].execute("lacp rate %s\n" % speed1)
        self.step.genInfo(rt19)
        time.sleep(3)
        rt20 = self.vrs_wan0[0]['vr_sess'].execute("no shutdown\n")
        self.step.genInfo(rt20)


    def config_Aruba8325_Fiber_LAN_LAG_LACP_VLAN(self,lagNum,vlan_num,mode1,speed1):
        self.step.genInfo(self.lan_switch4)
        self.vr_names = self.lan_switch4
        if len(self.vr_names) > 0:
            self.vrs_wan0 = createSpecificVRInfo(self.vr_names)
            time.sleep(15)

        self.vrs_wan0[0]['vr_sess'].flush()
        rt1 = self.vrs_wan0[0]['vr_sess'].execute("config t\n")
        self.step.genInfo(rt1)
        time.sleep(3)
        rt1 = self.vrs_wan0[0]['vr_sess'].execute("interface lag %s\n" % lagNum)
        self.step.genInfo(rt1)
        time.sleep(3)
        rt19 = self.vrs_wan0[0]['vr_sess'].execute("no shutdown\n")
        self.step.genInfo(rt19)
        time.sleep(3)
        rt19 = self.vrs_wan0[0]['vr_sess'].execute("no routing\n")
        self.step.genInfo(rt19)
        time.sleep(3)
        rt19 = self.vrs_wan0[0]['vr_sess'].execute("vlan trunk allow %s\n" % vlan_num)
        self.step.genInfo(rt19)
        time.sleep(3)
        rt19 = self.vrs_wan0[0]['vr_sess'].execute("lacp mode %s\n" % mode1)
        self.step.genInfo(rt19)
        time.sleep(3)
        rt19 = self.vrs_wan0[0]['vr_sess'].execute("lacp rate %s\n" % speed1)
        self.step.genInfo(rt19)
        time.sleep(3)
        rt20 = self.vrs_wan0[0]['vr_sess'].execute("no shutdown\n")
        self.step.genInfo(rt20)




    def config_LACP_LAG_Fiber_Aruba_Lan(self,lagNum,x,mode1,speed1):
        for key in list(self.Aruba8325_Fiber_Lan_vlan_dic1.keys()):
            if key == x:
                self.switch1_interf = self.Aruba8325_Fiber_Lan_vlan_dic1[key][0]
                self.vlan_num = self.Aruba8325_Fiber_Lan_vlan_dic1[key][1]
                self.step.genInfo("The current interface = %s" % x)
                self.step.genInfo(" vlan number = %s" % self.vlan_num)
    
        self.step.genInfo(self.lan_switch4)
        self.vr_names = self.lan_switch4
        if len(self.vr_names) > 0:
            self.vrs_wan0 = createSpecificVRInfo(self.vr_names)   
            time.sleep(15)  
        
        self.vrs_wan0[0]['vr_sess'].flush()
        rt1 = self.vrs_wan0[0]['vr_sess'].execute("config t\n")
        self.step.genInfo(rt1)
        rt1 = self.vrs_wan0[0]['vr_sess'].execute("interface lag %s\n" % lagNum)
        self.step.genInfo(rt1)
        rt19 = self.vrs_wan0[0]['vr_sess'].execute("no shutdown\n")  
        self.step.genInfo(rt19)
        rt19 = self.vrs_wan0[0]['vr_sess'].execute("no routing\n")  
        self.step.genInfo(rt19)
        rt19 = self.vrs_wan0[0]['vr_sess'].execute("vlan trunk native %s\n" % self.vlan_num)  
        self.step.genInfo(rt19)
        rt19 = self.vrs_wan0[0]['vr_sess'].execute("lacp mode %s\n" % mode1)  
        self.step.genInfo(rt19)
        rt19 = self.vrs_wan0[0]['vr_sess'].execute("lacp rate %s\n" % speed1)  
        self.step.genInfo(rt19)
        rt20 = self.vrs_wan0[0]['vr_sess'].execute("no shutdown\n")  
        self.step.genInfo(rt20)
        
        rt20 = self.vrs_wan0[0]['vr_sess'].execute("interface %s\n" % self.switch1_interf)  
        self.step.genInfo(rt20)
        rt20 = self.vrs_wan0[0]['vr_sess'].execute("no routing\n")  
        self.step.genInfo(rt20)
        rt20 = self.vrs_wan0[0]['vr_sess'].execute("lag %s\n" % lagNum)  
        self.step.genInfo(rt20)
        rt20 = self.vrs_wan0[0]['vr_sess'].execute("no shutdown\n")  
        self.step.genInfo(rt20)
        self.vrs_wan0[0]['vr_sess'].close()        


    def config_LACP_VLAN_LAG_Fiber_Aruba_Lan(self,lagNum,x,mode1,speed1):
        for key in list(self.Aruba8325_Fiber_Lan_vlan_dic1.keys()):
            if key == x:
                self.switch1_interf = self.Aruba8325_Fiber_Lan_vlan_dic1[key][0]
                self.vlan_num = self.Aruba8325_Fiber_Lan_vlan_dic1[key][1]
                self.step.genInfo("The current interface = %s" % x)
                self.step.genInfo(" vlan number = %s" % self.vlan_num)
    
        self.step.genInfo(self.lan_switch4)
        self.vr_names = self.lan_switch4
        if len(self.vr_names) > 0:
            self.vrs_wan0 = createSpecificVRInfo(self.vr_names)   
            time.sleep(15)  
        
        self.vrs_wan0[0]['vr_sess'].flush()
        rt1 = self.vrs_wan0[0]['vr_sess'].execute("config t\n")
        self.step.genInfo(rt1)
        rt1 = self.vrs_wan0[0]['vr_sess'].execute("interface lag %s\n" % lagNum)
        self.step.genInfo(rt1)
        rt19 = self.vrs_wan0[0]['vr_sess'].execute("no shutdown\n")  
        self.step.genInfo(rt19)
        rt19 = self.vrs_wan0[0]['vr_sess'].execute("no routing\n")  
        self.step.genInfo(rt19)
        rt19 = self.vrs_wan0[0]['vr_sess'].execute("vlan trunk allow %s\n" % self.vlan_num)  
        self.step.genInfo(rt19)
        rt19 = self.vrs_wan0[0]['vr_sess'].execute("lacp mode %s\n" % mode1)  
        self.step.genInfo(rt19)
        rt19 = self.vrs_wan0[0]['vr_sess'].execute("lacp rate %s\n" % speed1)  
        self.step.genInfo(rt19)
        rt20 = self.vrs_wan0[0]['vr_sess'].execute("no shutdown\n")  
        self.step.genInfo(rt20)
        
        rt20 = self.vrs_wan0[0]['vr_sess'].execute("interface %s\n" % self.switch1_interf)  
        self.step.genInfo(rt20)
        rt20 = self.vrs_wan0[0]['vr_sess'].execute("no routing\n")  
        self.step.genInfo(rt20)
        rt20 = self.vrs_wan0[0]['vr_sess'].execute("lag %s\n" % lagNum)  
        self.step.genInfo(rt20)
        rt20 = self.vrs_wan0[0]['vr_sess'].execute("no shutdown\n")  
        self.step.genInfo(rt20)
        self.vrs_wan0[0]['vr_sess'].close()        

    def config_Aruba8325_Fiber_WAN_LAG(self,lagNum,vlan_num1):
        self.step.genInfo(" pass in vlan number = %s" % vlan_num1)
        self.step.genInfo(self.wan_switch4)
        self.vr_names = self.wan_switch4
        if len(self.vr_names) > 0:
            self.vrs_wan0 = createSpecificVRInfo(self.vr_names)   
            time.sleep(15)  
        
        self.vrs_wan0[0]['vr_sess'].flush()
        rt1 = self.vrs_wan0[0]['vr_sess'].execute("config t\n")
        self.step.genInfo(rt1)
        rt1 = self.vrs_wan0[0]['vr_sess'].execute("interface lag %s\n" % lagNum)
        self.step.genInfo(rt1)
        rt19 = self.vrs_wan0[0]['vr_sess'].execute("no shutdown\n")  
        self.step.genInfo(rt19)
        rt19 = self.vrs_wan0[0]['vr_sess'].execute("no routing\n")  
        self.step.genInfo(rt19)
        self.step.genInfo("vlan trunk native %s\n" % vlan_num1)
        rt19 = self.vrs_wan0[0]['vr_sess'].execute("vlan trunk native %s\n" % vlan_num1)
        self.step.genInfo(rt19)
        self.step.genInfo("vlan trunk allowed %s\n" % vlan_num1)
        rt19 = self.vrs_wan0[0]['vr_sess'].execute("vlan trunk allowed %s\n" % vlan_num1)
        self.step.genInfo(rt19)
        rt19 = self.vrs_wan0[0]['vr_sess'].execute("no shutdown\n")
        
    def config_Aruba8325_Fiber_WAN_LAG_LACP(self,lagNum,vlan_num,mode1,speed1):
        self.step.genInfo(self.wan_switch4)
        self.vr_names = self.wan_switch4
        if len(self.vr_names) > 0:
            self.vrs_wan0 = createSpecificVRInfo(self.vr_names)   
            time.sleep(15)  
        
        self.vrs_wan0[0]['vr_sess'].flush()
        rt1 = self.vrs_wan0[0]['vr_sess'].execute("config t\n")
        self.step.genInfo(rt1)
        rt1 = self.vrs_wan0[0]['vr_sess'].execute("interface lag %s\n" % lagNum)
        self.step.genInfo(rt1)
        rt19 = self.vrs_wan0[0]['vr_sess'].execute("no shutdown\n")  
        self.step.genInfo(rt19)
        rt19 = self.vrs_wan0[0]['vr_sess'].execute("no routing\n")  
        self.step.genInfo(rt19)
        rt19 = self.vrs_wan0[0]['vr_sess'].execute("vlan trunk native %s\n" % vlan_num)
        self.step.genInfo(rt19)
        time.sleep(3)
        rt19 = self.vrs_wan0[0]['vr_sess'].execute("vlan trunk allowed %s\n" % vlan_num)
        self.step.genInfo(rt19)
        time.sleep(3)
        rt19 = self.vrs_wan0[0]['vr_sess'].execute("lacp mode %s\n" % mode1)  
        self.step.genInfo(rt19)
        time.sleep(3)
        rt19 = self.vrs_wan0[0]['vr_sess'].execute("lacp rate %s\n" % speed1)  
        self.step.genInfo(rt19)
        time.sleep(3)        
        rt19 = self.vrs_wan0[0]['vr_sess'].execute("no shutdown\n")


    def config_Aruba8325_Fiber_LAN_LAG_LACP(self,lagNum,vlan_num,mode1,speed1):
        self.step.genInfo(self.lan_switch4)
        self.vr_names = self.lan_switch4
        if len(self.vr_names) > 0:
            self.vrs_wan0 = createSpecificVRInfo(self.vr_names)   
            time.sleep(15)  
        
        self.vrs_wan0[0]['vr_sess'].flush()
        rt1 = self.vrs_wan0[0]['vr_sess'].execute("config t\n")
        self.step.genInfo(rt1)
        rt1 = self.vrs_wan0[0]['vr_sess'].execute("interface lag %s\n" % lagNum)
        self.step.genInfo(rt1)
        rt19 = self.vrs_wan0[0]['vr_sess'].execute("no shutdown\n")  
        self.step.genInfo(rt19)
        rt19 = self.vrs_wan0[0]['vr_sess'].execute("no routing\n")  
        self.step.genInfo(rt19)
        rt19 = self.vrs_wan0[0]['vr_sess'].execute("vlan trunk native %s\n" % vlan_num)
        self.step.genInfo(rt19)
        time.sleep(3)
        rt19 = self.vrs_wan0[0]['vr_sess'].execute("vlan trunk allowed %s\n" % vlan_num)
        self.step.genInfo(rt19)
        time.sleep(3)
        rt19 = self.vrs_wan0[0]['vr_sess'].execute("lacp mode %s\n" % mode1)  
        self.step.genInfo(rt19)
        time.sleep(3)
        rt19 = self.vrs_wan0[0]['vr_sess'].execute("lacp rate %s\n" % speed1)  
        self.step.genInfo(rt19)
        time.sleep(3)        
        rt19 = self.vrs_wan0[0]['vr_sess'].execute("no shutdown\n")
        

    def config_Aruba8325_Fiber_LAN_LAG(self,lagNum,vlan_num):
        self.step.genInfo(self.lan_switch4) 
        self.vr_names = self.lan_switch4
        if len(self.vr_names) > 0:
            self.vrs_wan0 = createSpecificVRInfo(self.vr_names)   
            time.sleep(15)  
        
        self.vrs_wan0[0]['vr_sess'].flush()
        rt1 = self.vrs_wan0[0]['vr_sess'].execute("config t\n")
        self.step.genInfo(rt1)
        rt1 = self.vrs_wan0[0]['vr_sess'].execute("interface lag %s\n" % lagNum)
        self.step.genInfo(rt1)
        rt19 = self.vrs_wan0[0]['vr_sess'].execute("no shutdown\n")  
        self.step.genInfo(rt19)
        rt19 = self.vrs_wan0[0]['vr_sess'].execute("no routing\n")  
        self.step.genInfo(rt19)
        rt19 = self.vrs_wan0[0]['vr_sess'].execute("vlan trunk native %s\n" % vlan_num)
        self.step.genInfo(rt19)
        rt19 = self.vrs_wan0[0]['vr_sess'].execute("vlan trunk allowed %s\n" % vlan_num)
        self.step.genInfo(rt19)
        rt19 = self.vrs_wan0[0]['vr_sess'].execute("no shutdown\n")

    def config_Static_LAG_Fiber_Aruba_Lan_MULTI_PORTS(self,lagNum,x):
        self.step.genInfo("config lag on interface = %s" % x)  
        for key in list(self.Aruba8325_Fiber_Lan_vlan_dic1.keys()):
            if key == x:
                self.switch1_interf = self.Aruba8325_Fiber_Lan_vlan_dic1[key][0]
        self.step.genInfo("The Aruba L3Switch current interface = %s" % self.switch1_interf)
                
        self.step.genInfo(self.lan_switch4)
        self.vr_names = self.lan_switch4
        if len(self.vr_names) > 0:
            self.vrs_wan0 = createSpecificVRInfo(self.vr_names)   
            time.sleep(15)  
        
        self.vrs_wan0[0]['vr_sess'].flush()
        rt1 = self.vrs_wan0[0]['vr_sess'].execute("config t\n")
        self.step.genInfo(rt1) 
        rt20 = self.vrs_wan0[0]['vr_sess'].execute("interface %s\n" % self.switch1_interf)  
        self.step.genInfo(rt20)
        rt20 = self.vrs_wan0[0]['vr_sess'].execute("no routing\n")  
        self.step.genInfo(rt20)
        rt20 = self.vrs_wan0[0]['vr_sess'].execute("lag %s\n" % lagNum)  
        time.sleep(3)
        rt20 = self.vrs_wan0[0]['vr_sess'].execute("lag %s\n" % lagNum)
        time.sleep(3)
        rt20 = self.vrs_wan0[0]['vr_sess'].execute("lag %s\n" % lagNum)
        time.sleep(3)
        self.step.genInfo(rt20)
        rt20 = self.vrs_wan0[0]['vr_sess'].execute("no shutdown\n")  
        self.step.genInfo(rt20)
        self.vrs_wan0[0]['vr_sess'].close()

        
    def config_Static_LAG_Fiber_Aruba_Wan_MULTI_PORTS(self,lagNum,x):
        self.step.genInfo("config lag on interface = %s" % x)  
        for key in list(self.Aruba8325_Fiber_Wan_vlan_dic1.keys()):
            if key == x:
                self.switch1_interf = self.Aruba8325_Fiber_Wan_vlan_dic1[key][0]
        self.step.genInfo("The Aruba L3Switch current interface = %s" % self.switch1_interf)
                
        self.step.genInfo(self.wan_switch4)
        self.vr_names = self.wan_switch4
        if len(self.vr_names) > 0:
            self.vrs_wan0 = createSpecificVRInfo(self.vr_names)   
            time.sleep(15)  
        
        self.vrs_wan0[0]['vr_sess'].flush()
        rt1 = self.vrs_wan0[0]['vr_sess'].execute("config t\n")
        self.step.genInfo(rt1) 
        rt20 = self.vrs_wan0[0]['vr_sess'].execute("interface %s\n" % self.switch1_interf)  
        self.step.genInfo(rt20)
        rt20 = self.vrs_wan0[0]['vr_sess'].execute("no routing\n")  
        self.step.genInfo(rt20)
        rt20 = self.vrs_wan0[0]['vr_sess'].execute("lag %s\n" % lagNum)  
        time.sleep(3)
        rt20 = self.vrs_wan0[0]['vr_sess'].execute("lag %s\n" % lagNum)
        time.sleep(3)
        rt20 = self.vrs_wan0[0]['vr_sess'].execute("lag %s\n" % lagNum)
        time.sleep(3)
        self.step.genInfo(rt20)
        rt20 = self.vrs_wan0[0]['vr_sess'].execute("no shutdown\n")  
        self.step.genInfo(rt20)
        self.vrs_wan0[0]['vr_sess'].close()
     

    def config_Static_LAG_Fiber_Aruba_Wan(self,lagNum,x):
        for key in list(self.Aruba8325_Fiber_Wan_vlan_dic1.keys()):
            if key == x:
                self.switch1_interf = self.Aruba8325_Fiber_Wan_vlan_dic1[key][0]
                self.vlan_num = self.Aruba8325_Fiber_Wan_vlan_dic1[key][1]
                self.step.genInfo("The current interface = %s" % x)
                self.step.genInfo(" vlan number = %s" % self.vlan_num)
    
        self.step.genInfo(self.wan_switch4)
        self.vr_names = self.wan_switch4
        if len(self.vr_names) > 0:
            self.vrs_wan0 = createSpecificVRInfo(self.vr_names)   
            time.sleep(15)  
        
        self.vrs_wan0[0]['vr_sess'].flush()
        rt1 = self.vrs_wan0[0]['vr_sess'].execute("config t\n")
        self.step.genInfo(rt1)
        rt1 = self.vrs_wan0[0]['vr_sess'].execute("interface lag %s\n" % lagNum)
        self.step.genInfo(rt1)
        rt19 = self.vrs_wan0[0]['vr_sess'].execute("no shutdown\n")  
        self.step.genInfo(rt19)
        rt19 = self.vrs_wan0[0]['vr_sess'].execute("no routing\n")  
        self.step.genInfo(rt19)
        rt19 = self.vrs_wan0[0]['vr_sess'].execute("vlan trunk native %s\n" % self.vlan_num)  
        self.step.genInfo(rt19)
        rt20 = self.vrs_wan0[0]['vr_sess'].execute("interface %s\n" % self.switch1_interf)  
        self.step.genInfo(rt20)
        rt20 = self.vrs_wan0[0]['vr_sess'].execute("no routing\n")  
        self.step.genInfo(rt20)
        rt20 = self.vrs_wan0[0]['vr_sess'].execute("lag %s\n" % lagNum)  
        self.step.genInfo(rt20)
        rt20 = self.vrs_wan0[0]['vr_sess'].execute("lag %s\n" % lagNum)
        self.step.genInfo(rt20)
        rt20 = self.vrs_wan0[0]['vr_sess'].execute("lag %s\n" % lagNum)
        self.step.genInfo(rt20)

        rt20 = self.vrs_wan0[0]['vr_sess'].execute("no shutdown\n")  
        self.step.genInfo(rt20)
        self.vrs_wan0[0]['vr_sess'].close()        



    def config_Static_LAG_Fiber_Aruba_Wan_Just_LAG(self,lagNum,x):
        for key in list(self.Aruba8325_Fiber_Wan_vlan_dic1.keys()):
            if key == x:
                self.switch1_interf = self.Aruba8325_Fiber_Wan_vlan_dic1[key][0]
                self.vlan_num = self.Aruba8325_Fiber_Wan_vlan_dic1[key][1]
                self.step.genInfo("The current interface = %s" % x)
                self.step.genInfo(" vlan number = %s" % self.vlan_num)
    
        self.step.genInfo(self.wan_switch4)
        self.vr_names = self.wan_switch4
        if len(self.vr_names) > 0:
            self.vrs_wan0 = createSpecificVRInfo(self.vr_names)   
            time.sleep(15)  
        
        self.vrs_wan0[0]['vr_sess'].flush()
        rt1 = self.vrs_wan0[0]['vr_sess'].execute("config t\n")
        self.step.genInfo(rt1)
        rt1 = self.vrs_wan0[0]['vr_sess'].execute("interface lag %s\n" % lagNum)
        self.step.genInfo(rt1)
        rt19 = self.vrs_wan0[0]['vr_sess'].execute("no shutdown\n")  
        self.step.genInfo(rt19)
        rt19 = self.vrs_wan0[0]['vr_sess'].execute("no routing\n")  
        self.step.genInfo(rt19)
        rt19 = self.vrs_wan0[0]['vr_sess'].execute("vlan trunk native %s\n" % self.vlan_num)  
        self.step.genInfo(rt19)
        self.vrs_wan0[0]['vr_sess'].close()        



    def config_Static_LAG_Fiber_Aruba_Wan_Just_Port(self,lagNum,x):
        for key in list(self.Aruba8325_Fiber_Wan_vlan_dic1.keys()):
            if key == x:
                self.switch1_interf = self.Aruba8325_Fiber_Wan_vlan_dic1[key][0]
                self.vlan_num = self.Aruba8325_Fiber_Wan_vlan_dic1[key][1]
                self.step.genInfo("The current interface = %s" % x)
                self.step.genInfo(" vlan number = %s" % self.vlan_num)
    
        self.step.genInfo(self.wan_switch4)
        self.vr_names = self.wan_switch4
        if len(self.vr_names) > 0:
            self.vrs_wan0 = createSpecificVRInfo(self.vr_names)   
            time.sleep(15)  
        
        self.vrs_wan0[0]['vr_sess'].flush()
        rt1 = self.vrs_wan0[0]['vr_sess'].execute("config t\n")
        self.step.genInfo(rt1)
        rt20 = self.vrs_wan0[0]['vr_sess'].execute("interface %s\n" % self.switch1_interf)  
        self.step.genInfo(rt20)
        rt20 = self.vrs_wan0[0]['vr_sess'].execute("no routing\n")  
        self.step.genInfo(rt20)
        rt20 = self.vrs_wan0[0]['vr_sess'].execute("speed 1000-full\n")  
        self.step.genInfo(rt20)
        rt20 = self.vrs_wan0[0]['vr_sess'].execute("lag %s\n" % lagNum)  
        self.step.genInfo(rt20)
        rt20 = self.vrs_wan0[0]['vr_sess'].execute("no shutdown\n")  
        self.step.genInfo(rt20)
        self.vrs_wan0[0]['vr_sess'].close()        


    def delete_Static_LAG_Fiber_Aruba_Wan(self,lagNum):
        #for key in list(self.Aruba8325_Fiber_Wan_vlan_dic1.keys()):
        #    if key == x:
        #        self.switch1_interf = self.Aruba8325_Fiber_Wan_vlan_dic1[key][0]
        #        self.vlan_num = self.Aruba8325_Fiber_Wan_vlan_dic1[key][1]
        #        self.step.genInfo("The current interface = %s" % x)
        #        self.step.genInfo(" vlan number = %s" % self.vlan_num)
    
        self.step.genInfo(self.wan_switch4)
        self.vr_names = self.wan_switch4
        if len(self.vr_names) > 0:
            self.vrs_wan0 = createSpecificVRInfo(self.vr_names)   
            time.sleep(15)  
        
        self.vrs_wan0[0]['vr_sess'].flush()
        rt1 = self.vrs_wan0[0]['vr_sess'].execute("config t\n")
        self.step.genInfo(rt1)
        rt1 = self.vrs_wan0[0]['vr_sess'].execute("no interface lag %s\n" % lagNum)
        self.step.genInfo(rt1)
        self.vrs_wan0[0]['vr_sess'].close()        



    def config_Static_LAG_Fiber_Aruba_Lan(self,lagNum,x):
        for key in list(self.Aruba8325_Fiber_Lan_vlan_dic1.keys()):
            if key == x:
                self.switch1_interf = self.Aruba8325_Fiber_Lan_vlan_dic1[key][0]
                self.vlan_num = self.Aruba8325_Fiber_Lan_vlan_dic1[key][1]
                self.step.genInfo("The current interface = %s" % x)
                self.step.genInfo(" vlan number = %s" % self.vlan_num)
    
        self.step.genInfo(self.lan_switch4)
        self.vr_names = self.lan_switch4
        if len(self.vr_names) > 0:
            self.vrs_wan0 = createSpecificVRInfo(self.vr_names)   
            time.sleep(15)  
        
        self.vrs_wan0[0]['vr_sess'].flush()
        rt1 = self.vrs_wan0[0]['vr_sess'].execute("config t\n")
        self.step.genInfo(rt1)
        rt1 = self.vrs_wan0[0]['vr_sess'].execute("interface lag %s\n" % lagNum)
        self.step.genInfo(rt1)
        rt19 = self.vrs_wan0[0]['vr_sess'].execute("no shutdown\n")  
        self.step.genInfo(rt19)
        rt19 = self.vrs_wan0[0]['vr_sess'].execute("no routing\n")  
        self.step.genInfo(rt19)
        rt19 = self.vrs_wan0[0]['vr_sess'].execute("vlan trunk native %s\n" % self.vlan_num)  
        self.step.genInfo(rt19)
        rt19 = self.vrs_wan0[0]['vr_sess'].execute("interface %s\n" % self.switch1_interf)  
        self.step.genInfo(rt19)
        rt19 = self.vrs_wan0[0]['vr_sess'].execute("lag %s\n" % lagNum)  
        self.step.genInfo(rt19)
        rt19 = self.vrs_wan0[0]['vr_sess'].execute("lag %s\n" % lagNum)
        self.step.genInfo(rt19)
        rt19 = self.vrs_wan0[0]['vr_sess'].execute("lag %s\n" % lagNum)
        self.step.genInfo(rt19)

        rt19 = self.vrs_wan0[0]['vr_sess'].execute("no shutdown\n")  
        self.step.genInfo(rt19)
        self.vrs_wan0[0]['vr_sess'].close()        

        self.spsessions[0].execute("system auto-subnet add-local-lan enable")
        self.spsessions[0].execute("system auto-subnet add-local-wan enable")
        self.spsessions[0].execute("system subnet redistribute enable")



    def config_Static_LAG_With_Vlan_Fiber_Aruba_Lan(self,lagNum,x):
        for key in list(self.Aruba8325_Fiber_Lan_vlan_dic1.keys()):
            if key == x:
                self.switch1_interf = self.Aruba8325_Fiber_Lan_vlan_dic1[key][0]
                self.vlan_num = self.Aruba8325_Fiber_Lan_vlan_dic1[key][1]
                self.step.genInfo("The current interface = %s" % x)
                self.step.genInfo(" vlan number = %s" % self.vlan_num)
    
        self.step.genInfo(self.lan_switch4)
        self.vr_names = self.lan_switch4
        if len(self.vr_names) > 0:
            self.vrs_wan0 = createSpecificVRInfo(self.vr_names)   
            time.sleep(15)  
        
        self.vrs_wan0[0]['vr_sess'].flush()
        rt1 = self.vrs_wan0[0]['vr_sess'].execute("config t\n")
        self.step.genInfo(rt1)
        rt1 = self.vrs_wan0[0]['vr_sess'].execute("interface lag %s\n" % lagNum)
        self.step.genInfo(rt1)
        rt19 = self.vrs_wan0[0]['vr_sess'].execute("no shutdown\n")  
        self.step.genInfo(rt19)
        rt19 = self.vrs_wan0[0]['vr_sess'].execute("no routing\n")  
        self.step.genInfo(rt19)
        rt19 = self.vrs_wan0[0]['vr_sess'].execute("vlan trunk allowed %s\n" % self.vlan_num)  
        self.step.genInfo(rt19)
        rt19 = self.vrs_wan0[0]['vr_sess'].execute("interface %s\n" % self.switch1_interf)  
        self.step.genInfo(rt19)
        rt19 = self.vrs_wan0[0]['vr_sess'].execute("lag %s\n" % lagNum)  
        self.step.genInfo(rt19)
        rt19 = self.vrs_wan0[0]['vr_sess'].execute("no shutdown\n")  
        self.step.genInfo(rt19)
        self.vrs_wan0[0]['vr_sess'].close()        



    def config_Static_LAG_With_Vlan_Fiber_Aruba_Wan(self,lagNum,x):
        for key in list(self.Aruba8325_Fiber_Wan_vlan_dic1.keys()):
            if key == x:
                self.switch1_interf = self.Aruba8325_Fiber_Wan_vlan_dic1[key][0]
                self.vlan_num = self.Aruba8325_Fiber_Wan_vlan_dic1[key][1]
                self.step.genInfo("The current interface = %s" % x)
                self.step.genInfo(" vlan number = %s" % self.vlan_num)
    
        self.step.genInfo(self.wan_switch4)
        self.vr_names = self.wan_switch4
        if len(self.vr_names) > 0:
            self.vrs_wan0 = createSpecificVRInfo(self.vr_names)   
            time.sleep(15)  
        
        self.vrs_wan0[0]['vr_sess'].flush()
        rt1 = self.vrs_wan0[0]['vr_sess'].execute("config t\n")
        self.step.genInfo(rt1)
        rt1 = self.vrs_wan0[0]['vr_sess'].execute("interface lag %s\n" % lagNum)
        self.step.genInfo(rt1)
        rt19 = self.vrs_wan0[0]['vr_sess'].execute("no shutdown\n")  
        self.step.genInfo(rt19)
        rt19 = self.vrs_wan0[0]['vr_sess'].execute("no routing\n")  
        self.step.genInfo(rt19)
        rt19 = self.vrs_wan0[0]['vr_sess'].execute("vlan trunk allowed %s\n" % self.vlan_num)  
        self.step.genInfo(rt19)
        rt19 = self.vrs_wan0[0]['vr_sess'].execute("interface %s\n" % self.switch1_interf)  
        self.step.genInfo(rt19)
        rt19 = self.vrs_wan0[0]['vr_sess'].execute("lag %s\n" % lagNum)  
        self.step.genInfo(rt19)
        rt19 = self.vrs_wan0[0]['vr_sess'].execute("no shutdown\n")  
        self.step.genInfo(rt19)
        self.vrs_wan0[0]['vr_sess'].close()        


    def config_Aruba8325_Fiber_WAN_LAG_VLAN(self,lagNum,vlan_num):
        self.step.genInfo(self.wan_switch4)
        self.vr_names = self.wan_switch4
        if len(self.vr_names) > 0:
            self.vrs_wan0 = createSpecificVRInfo(self.vr_names)
            time.sleep(15)

        self.vrs_wan0[0]['vr_sess'].flush()
        rt1 = self.vrs_wan0[0]['vr_sess'].execute("config t\n")
        self.step.genInfo(rt1)
        rt1 = self.vrs_wan0[0]['vr_sess'].execute("interface lag %s\n" % lagNum)
        self.step.genInfo(rt1)
        rt19 = self.vrs_wan0[0]['vr_sess'].execute("no shutdown\n")
        self.step.genInfo(rt19)
        rt19 = self.vrs_wan0[0]['vr_sess'].execute("no routing\n")
        self.step.genInfo(rt19)
        rt19 = self.vrs_wan0[0]['vr_sess'].execute("vlan trunk allowed %s\n" % vlan_num)
        self.step.genInfo(rt19)


    def config_Aruba8325_Fiber_LAN_LAG_VLAN(self,lagNum,vlan_num):
        self.step.genInfo(self.lan_switch4)
        self.vr_names = self.lan_switch4
        if len(self.vr_names) > 0:
            self.vrs_wan0 = createSpecificVRInfo(self.vr_names)
            time.sleep(15)

        self.vrs_wan0[0]['vr_sess'].flush()
        rt1 = self.vrs_wan0[0]['vr_sess'].execute("config t\n")
        self.step.genInfo(rt1)
        rt1 = self.vrs_wan0[0]['vr_sess'].execute("interface lag %s\n" % lagNum)
        self.step.genInfo(rt1)
        rt19 = self.vrs_wan0[0]['vr_sess'].execute("no shutdown\n")
        self.step.genInfo(rt19)
        rt19 = self.vrs_wan0[0]['vr_sess'].execute("no routing\n")
        self.step.genInfo(rt19)
        rt19 = self.vrs_wan0[0]['vr_sess'].execute("vlan trunk allowed %s\n" % vlan_num)
        self.step.genInfo(rt19)



    def delete_Static_LAG_Fiber_Aruba_Lan(self,lagNum):
        #for key in list(self.Aruba8325_Fiber_Lan_vlan_dic1.keys()):
        #    if key == x:
        #        self.switch1_interf = self.Aruba8325_Fiber_Lan_vlan_dic1[key][0]
        #        self.vlan_num = self.Aruba8325_Fiber_Lan_vlan_dic1[key][1]
        #        self.step.genInfo("The current interface = %s" % x)
        #        self.step.genInfo(" vlan number = %s" % self.vlan_num)
    
        self.step.genInfo(self.lan_switch4)
        self.vr_names = self.lan_switch4
        if len(self.vr_names) > 0:
            self.vrs_wan0 = createSpecificVRInfo(self.vr_names)   
            time.sleep(15)  
        
        self.vrs_wan0[0]['vr_sess'].flush()
        rt1 = self.vrs_wan0[0]['vr_sess'].execute("config t\n")
        self.step.genInfo(rt1)
        rt1 = self.vrs_wan0[0]['vr_sess'].execute("no interface lag %s\n" % lagNum)
        self.step.genInfo(rt1)
        self.vrs_wan0[0]['vr_sess'].close()        


    def config_staticRoute_Fiber_Aruba_Wan(self,destip,sip):
        self.step.genInfo("destip = %s" % destip)
        self.step.genInfo("sip = %s" % sip)
        self.step.genInfo(self.wan_switch4)
        self.vr_names = self.wan_switch4
        if len(self.vr_names) > 0:
            self.vrs_wan0 = createSpecificVRInfo(self.vr_names)   
            time.sleep(15)  
        
        self.vrs_wan0[0]['vr_sess'].flush()
        rt1 = self.vrs_wan0[0]['vr_sess'].execute("config t\n")
        self.step.genInfo(rt1)
        rt1 = self.vrs_wan0[0]['vr_sess'].execute("show version\n")
        self.step.genInfo(rt1)
        self.step.genInfo((("ip route %s 255.255.255.0 %s\n")) % (destip, sip))
        #rt19 = self.vrs_wan0[0]['vr_sess'].execute("ip route <redacted-ip> 255.255.255.0 <redacted-ip>\n")  
        #self.step.genInfo(rt19)
        rt19 = self.vrs_wan0[0]['vr_sess'].execute((("ip route %s 255.255.255.0 %s\n")) % (destip, sip))  
        self.step.genInfo(rt19)
        self.vrs_wan0[0]['vr_sess'].close()        


    def config_static_32bit_Route_Fiber_Aruba_Wan(self,destip,sip):
        self.step.genInfo("destip = %s" % destip)
        self.step.genInfo("sip = %s" % sip)
        self.step.genInfo(self.wan_switch4)
        self.vr_names = self.wan_switch4
        if len(self.vr_names) > 0:
            self.vrs_wan0 = createSpecificVRInfo(self.vr_names)   
            time.sleep(15)  
        
        self.vrs_wan0[0]['vr_sess'].flush()
        rt1 = self.vrs_wan0[0]['vr_sess'].execute("config t\n")
        self.step.genInfo(rt1)
        rt1 = self.vrs_wan0[0]['vr_sess'].execute("show version\n")
        self.step.genInfo(rt1)
        self.step.genInfo((("ip route %s 255.255.255.255 %s\n")) % (destip, sip))
        #rt19 = self.vrs_wan0[0]['vr_sess'].execute("ip route <redacted-ip> 255.255.255.255 <redacted-ip>\n")  
        #self.step.genInfo(rt19)
        rt19 = self.vrs_wan0[0]['vr_sess'].execute((("ip route %s 255.255.255.255 %s\n")) % (destip, sip))  
        self.step.genInfo(rt19)
        self.vrs_wan0[0]['vr_sess'].close()        


    def delete_static_32bit_Route_Fiber_Aruba_Wan(self,destip,sip):
        self.vr_names = self.wan_switch4
        if len(self.vr_names) > 0:
            self.vrs_tlan0 = createSpecificVRInfo(self.vr_names)   
            time.sleep(15)         
        self.vrs_tlan0[0]['vr_sess'].flush()
        self.step.genInfo("config t\n")
        self.vrs_tlan0[0]['vr_sess'].execute("config t\n") 
        self.step.genInfo((("no ip route %s 255.255.255.255 %s\n")) % (destip, sip))
        rt2 = self.vrs_tlan0[0]['vr_sess'].execute((("no ip route %s 255.255.255.255 %s\n")) % (destip, sip)) 
        self.step.genInfo(rt2)        
        self.vrs_tlan0[0]['vr_sess'].close()    


        
    def delete_staticRoute_Fiber_Aruba_Wan(self,destip,sip):
        self.vr_names = self.wan_switch4
        if len(self.vr_names) > 0:
            self.vrs_tlan0 = createSpecificVRInfo(self.vr_names)   
            time.sleep(15)  
        
        self.vrs_tlan0[0]['vr_sess'].flush()
        self.vrs_tlan0[0]['vr_sess'].execute("config t\n") 
        rt2 = self.vrs_tlan0[0]['vr_sess'].execute((("no ip route %s 255.255.255.0 %s\n")) % (destip, sip)) 
        self.step.genInfo(rt2)        
        self.vrs_tlan0[0]['vr_sess'].close()    
        
        
    def config_staticRoute_Fiber_Aruba_Lan(self,destip,sip):
        self.step.genStep(" Config Static Route in ArubaLan Switch ")
        self.step.genStep((("ip route %s 255.255.255.0 %s\n")) % (destip, sip))
        self.vr_names_tlan0 = self.lan_switch4
        if len(self.vr_names_tlan0) > 0:
            self.vrs_tlan0 = createSpecificVRInfo(self.vr_names_tlan0)   
            time.sleep(15)  
        
        self.vrs_tlan0[0]['vr_sess'].flush()
        self.vrs_tlan0[0]['vr_sess'].execute("config t\n") 
        rt1 = self.vrs_tlan0[0]['vr_sess'].execute((("ip route %s 255.255.255.0 %s\n")) % (destip, sip))  
        self.step.genInfo(rt1)
        self.vrs_tlan0[0]['vr_sess'].close()


    def config_static_32bit_Route_Fiber_Aruba_Lan(self,destip,sip):
        self.vr_names_tlan0 = self.lan_switch4
        self.step.genInfo((("ip route %s 255.255.255.255 %s\n")) % (destip, sip))  
        if len(self.vr_names_tlan0) > 0:
            self.vrs_tlan0 = createSpecificVRInfo(self.vr_names_tlan0)   
            time.sleep(15)  
        
        self.vrs_tlan0[0]['vr_sess'].flush()
        self.step.genInfo("config t\n")
        self.vrs_tlan0[0]['vr_sess'].execute("config t\n") 
        self.step.genInfo((("ip route %s 255.255.255.255 %s\n")) % (destip, sip))
        rt1 = self.vrs_tlan0[0]['vr_sess'].execute((("ip route %s 255.255.255.255 %s\n")) % (destip, sip))  
        self.step.genInfo(rt1)
        self.vrs_tlan0[0]['vr_sess'].close()


    def delete_static_32bit_Route_Fiber_Aruba_Lan(self,destip,sip):
        self.vr_names_tlan0 = self.lan_switch4
        if len(self.vr_names_tlan0) > 0:
            self.vrs_tlan0 = createSpecificVRInfo(self.vr_names_tlan0)   
            time.sleep(15)  
        
        self.vrs_tlan0[0]['vr_sess'].flush()
        self.vrs_tlan0[0]['vr_sess'].execute("config t\n") 
        self.vrs_tlan0[0]['vr_sess'].execute((("no ip route %s 255.255.255.255 %s\n")) % (destip, sip))  
        self.vrs_tlan0[0]['vr_sess'].close()


    def delete_staticRoute_Fiber_Aruba_Lan(self,destip,sip):
        self.vr_names_tlan0 = self.lan_switch4
        if len(self.vr_names_tlan0) > 0:
            self.vrs_tlan0 = createSpecificVRInfo(self.vr_names_tlan0)   
            time.sleep(15)  
        
        self.vrs_tlan0[0]['vr_sess'].flush()
        self.vrs_tlan0[0]['vr_sess'].execute("config t\n") 
        self.vrs_tlan0[0]['vr_sess'].execute((("no ip route %s 255.255.255.0 %s\n")) % (destip, sip))  
        self.vrs_tlan0[0]['vr_sess'].close()


    def check_porchannelnumber_exist_cisco3850_4(self):
        isexist = False
        for ab in range(20):
            if isexist == False:
                portchannel_num = random.randint(1,128) 
                self.port_channel_num =  "port-channel %s" % portchannel_num 
                self.step.genInfo(self.port_channel_num)
               
                self.vr_names_tlan0 = self.wan_switch3
                if len(self.vr_names_tlan0) > 0:
                    self.vrs_tlan0 = createSpecificVRInfo(self.vr_names_tlan0)   
                time.sleep(15)  
                self.vrs_tlan0[0]['vr_sess'].flush()
                self.switchInfo1 = self.vrs_tlan0[0]['vr_sess'].execute("show interface %s\n" % self.port_channel_num)
                self.step.genInfo(self.switchInfo1)
                #self.m1 = re.search('Port-channel%s is' % portchannelnumber, self.switchInfo1)
                self.m1 = re.search('Invalid input detected at', self.switchInfo1)
                if self.m1 != None:
                    self.step.genInfo(" it is here, found match. ")
                    self.step.genInfo(self.m1.group())
                    isexist = True
                    self.step.genInfo(" before return %s" % isexist)
                    self.vrs_tlan0[0]['vr_sess'].close()
                    return portchannel_num, self.port_channel_num
                else:
                    self.step.genInfo(" NOT find match. ")
                    self.step.genInfo(" before return %s" % isexist)
                    self.vrs_tlan0[0]['vr_sess'].close()
                    isexist = False
            

        

    def check_porchannelnumber_exist_cisco3850_5(self):
        isexist = False
        for ab in range(20):
            if isexist == False:
                portchannel_num = random.randint(1,128) 
                self.port_channel_num =  "port-channel %s" % portchannel_num 
                self.step.genInfo(self.port_channel_num)
               
                self.vr_names_tlan0 = self.lan_switch3
                if len(self.vr_names_tlan0) > 0:
                    self.vrs_tlan0 = createSpecificVRInfo(self.vr_names_tlan0)   
                time.sleep(15)  
                self.vrs_tlan0[0]['vr_sess'].flush()
                self.switchInfo1 = self.vrs_tlan0[0]['vr_sess'].execute("show interface %s\n" % self.port_channel_num)
                self.step.genInfo(self.switchInfo1)
                #self.m1 = re.search('Port-channel%s is' % portchannelnumber, self.switchInfo1)
                self.m1 = re.search('Invalid input detected at', self.switchInfo1)
                if self.m1 != None:
                    self.step.genInfo(" it is here, found match. ")
                    self.step.genInfo(self.m1.group())
                    isexist = True
                    self.step.genInfo(" before return %s" % isexist)
                    self.vrs_tlan0[0]['vr_sess'].close()
                    return portchannel_num, self.port_channel_num
                else:
                    self.step.genInfo(" NOT find match. ")
                    self.step.genInfo(" before return %s" % isexist)
                    self.vrs_tlan0[0]['vr_sess'].close()
                    isexist = False        
        
        
        


    def config_wan_cisco3850_4_PortChannel_interface(self, interf, port_channel):
        for key in list(self.cisco3850_4_native_vlan_Dic.keys()):
            if key == interf:
                self.nativeVlan_num = self.cisco3850_4_native_vlan_Dic[key] 
 
        self.vr_names_tlan0 = self.wan_switch3
        self.step.genInfo("wan_switch3 = %s" % self.wan_switch3)
        self.step.genInfo("vr_names_tlan0 = %s" % self.vr_names_tlan0)
        if len(self.vr_names_tlan0) > 0:
            self.vrs_tlan0 = createSpecificVRInfo(self.vr_names_tlan0)   
            time.sleep(15)  
            self.vrs_tlan0[0]['vr_sess'].flush()
            self.switchInfo1 = self.vrs_tlan0[0]['vr_sess'].execute("config t\n")
            self.step.genInfo("interface %s\n" % port_channel)
            self.vrs_tlan0[0]['vr_sess'].execute("interface %s\n" % port_channel)
            self.step.genInfo("no switchport\n")
            self.vrs_tlan0[0]['vr_sess'].execute("no switchport\n") 
            self.vrs_tlan0[0]['vr_sess'].close()            
        
        for y1 in range(2):
            self.vr_names_tlan0 = self.wan_switch3
            if len(self.vr_names_tlan0) > 0:
                self.vrs_tlan0 = createSpecificVRInfo(self.vr_names_tlan0)   
                time.sleep(15)  
        
            self.vrs_tlan0[0]['vr_sess'].flush()
            self.switchInfo1 = self.vrs_tlan0[0]['vr_sess'].execute("config t\n")
            self.step.genInfo("interface %s\n" % port_channel)
            self.vrs_tlan0[0]['vr_sess'].execute("interface %s\n" % port_channel)
            self.step.genInfo("switchport\n")
            self.vrs_tlan0[0]['vr_sess'].execute("switchport\n")
            self.step.genInfo("switchport mode trunk\n")
            self.vrs_tlan0[0]['vr_sess'].execute("switchport mode trunk\n")
            self.step.genInfo("switchport trunk native vlan %s\n" % self.nativeVlan_num)
            self.vrs_tlan0[0]['vr_sess'].execute("switchport trunk native vlan %s\n" % self.nativeVlan_num)
            self.vrs_tlan0[0]['vr_sess'].execute("switchport trunk native vlan %s\n" % self.nativeVlan_num)
            self.step.genInfo("switchport trunk allowed vlan %s\n" % self.nativeVlan_num)
            self.vrs_tlan0[0]['vr_sess'].execute("switchport trunk allowed vlan %s\n" % self.nativeVlan_num)
            self.vrs_tlan0[0]['vr_sess'].execute("switchport trunk allowed vlan %s\n" % self.nativeVlan_num)
            self.vrs_tlan0[0]['vr_sess'].close()



    def config_lan_cisco3850_5_PortChannel_interface(self, interf, port_channel):
        for key in list(self.cisco3850_5_native_vlan_Dic.keys()):
            if key == interf:
                self.nativeVlan_num = self.cisco3850_5_native_vlan_Dic[key] 
 
        self.vr_names_tlan0 = self.lan_switch3
        self.step.genInfo("lan_switch3 = %s" % self.lan_switch3)
        self.step.genInfo("vr_names_tlan0 = %s" % self.vr_names_tlan0)
        if len(self.vr_names_tlan0) > 0:
            self.vrs_tlan0 = createSpecificVRInfo(self.vr_names_tlan0)   
            time.sleep(15)  
            self.vrs_tlan0[0]['vr_sess'].flush()
            self.switchInfo1 = self.vrs_tlan0[0]['vr_sess'].execute("config t\n")
            self.step.genInfo("interface %s\n" % port_channel)
            self.vrs_tlan0[0]['vr_sess'].execute("interface %s\n" % port_channel)
            self.step.genInfo("no switchport\n")
            self.vrs_tlan0[0]['vr_sess'].execute("no switchport\n") 
            self.vrs_tlan0[0]['vr_sess'].close()            
        
        for y1 in range(2):
            self.vr_names_tlan0 = self.lan_switch3
            if len(self.vr_names_tlan0) > 0:
                self.vrs_tlan0 = createSpecificVRInfo(self.vr_names_tlan0)   
                time.sleep(15)  
        
            self.vrs_tlan0[0]['vr_sess'].flush()
            self.switchInfo1 = self.vrs_tlan0[0]['vr_sess'].execute("config t\n")
            self.step.genInfo("interface %s\n" % port_channel)
            self.vrs_tlan0[0]['vr_sess'].execute("interface %s\n" % port_channel)
            self.step.genInfo("switchport\n")
            self.vrs_tlan0[0]['vr_sess'].execute("switchport\n")
            self.step.genInfo("switchport mode trunk\n")
            self.vrs_tlan0[0]['vr_sess'].execute("switchport mode trunk\n")
            self.step.genInfo("switchport trunk native vlan %s\n" % self.nativeVlan_num)
            self.vrs_tlan0[0]['vr_sess'].execute("switchport trunk native vlan %s\n" % self.nativeVlan_num)
            self.vrs_tlan0[0]['vr_sess'].execute("switchport trunk native vlan %s\n" % self.nativeVlan_num)
            self.step.genInfo("switchport trunk allowed vlan %s\n" % self.nativeVlan_num)
            self.vrs_tlan0[0]['vr_sess'].execute("switchport trunk allowed vlan %s\n" % self.nativeVlan_num)
            self.vrs_tlan0[0]['vr_sess'].execute("switchport trunk allowed vlan %s\n" % self.nativeVlan_num)
            self.vrs_tlan0[0]['vr_sess'].close()



    
    def lan_cisco3850_5_VLAN_portchannel_allowed_config(self, interf, port_channel):
        for key in list(self.cisco3850_5_native_vlan_Dic.keys()):
            if key == interf:
                self.nativeVlan_num = self.cisco3850_5_native_vlan_Dic[key] 
 
        self.vr_names_tlan0 = self.lan_switch3
        if len(self.vr_names_tlan0) > 0:
            self.vrs_tlan0 = createSpecificVRInfo(self.vr_names_tlan0)   
            time.sleep(15)  
            self.vrs_tlan0[0]['vr_sess'].flush()
            self.switchInfo1 = self.vrs_tlan0[0]['vr_sess'].execute("config t\n")
            self.step.genInfo("interface %s\n" % port_channel)
            self.vrs_tlan0[0]['vr_sess'].execute("interface %s\n" % port_channel)
            self.step.genInfo("no switchport\n")
            self.vrs_tlan0[0]['vr_sess'].execute("no switchport\n") 
            self.vrs_tlan0[0]['vr_sess'].close()            
        
        for y1 in range(2):
            self.vr_names_tlan0 = self.lan_switch3
            if len(self.vr_names_tlan0) > 0:
                self.vrs_tlan0 = createSpecificVRInfo(self.vr_names_tlan0)   
                time.sleep(15)  
        
            self.vrs_tlan0[0]['vr_sess'].flush()
            self.switchInfo1 = self.vrs_tlan0[0]['vr_sess'].execute("config t\n")
            self.step.genInfo("interface %s\n" % port_channel)
            self.vrs_tlan0[0]['vr_sess'].execute("interface %s\n" % port_channel)
            self.step.genInfo("switchport\n")
            self.vrs_tlan0[0]['vr_sess'].execute("switchport\n")
            self.step.genInfo("switchport mode trunk\n")
            self.vrs_tlan0[0]['vr_sess'].execute("switchport mode trunk\n")
            self.step.genInfo("switchport trunk allowed vlan %s\n" % self.nativeVlan_num)
            self.vrs_tlan0[0]['vr_sess'].execute("switchport trunk allowed vlan %s\n" % self.nativeVlan_num)
            self.vrs_tlan0[0]['vr_sess'].execute("switchport trunk allowed vlan %s\n" % self.nativeVlan_num)
            self.vrs_tlan0[0]['vr_sess'].close()



    def wan_cisco3850_4_VLAN_portchannel_allowed_config(self, interf, port_channel):
        for key in list(self.cisco3850_4_native_vlan_Dic.keys()):
            if key == interf:
                self.nativeVlan_num = self.cisco3850_4_native_vlan_Dic[key] 
 
        self.vr_names_tlan0 = self.wan_switch3
        if len(self.vr_names_tlan0) > 0:
            self.vrs_tlan0 = createSpecificVRInfo(self.vr_names_tlan0)   
            time.sleep(15)  
            self.vrs_tlan0[0]['vr_sess'].flush()
            self.switchInfo1 = self.vrs_tlan0[0]['vr_sess'].execute("config t\n")
            self.step.genInfo("interface %s\n" % port_channel)
            self.vrs_tlan0[0]['vr_sess'].execute("interface %s\n" % port_channel)
            self.step.genInfo("no switchport\n")
            self.vrs_tlan0[0]['vr_sess'].execute("no switchport\n") 
            self.vrs_tlan0[0]['vr_sess'].close()            
        
        for y1 in range(2):
            self.vr_names_tlan0 = self.wan_switch3
            if len(self.vr_names_tlan0) > 0:
                self.vrs_tlan0 = createSpecificVRInfo(self.vr_names_tlan0)   
                time.sleep(15)  
        
            self.vrs_tlan0[0]['vr_sess'].flush()
            self.switchInfo1 = self.vrs_tlan0[0]['vr_sess'].execute("config t\n")
            self.step.genInfo("interface %s\n" % port_channel)
            self.vrs_tlan0[0]['vr_sess'].execute("interface %s\n" % port_channel)
            self.step.genInfo("switchport\n")
            self.vrs_tlan0[0]['vr_sess'].execute("switchport\n")
            self.step.genInfo("switchport mode trunk\n")
            self.vrs_tlan0[0]['vr_sess'].execute("switchport mode trunk\n")
            self.step.genInfo("switchport trunk allowed vlan %s\n" % self.nativeVlan_num)
            self.vrs_tlan0[0]['vr_sess'].execute("switchport trunk allowed vlan %s\n" % self.nativeVlan_num)
            self.vrs_tlan0[0]['vr_sess'].execute("switchport trunk allowed vlan %s\n" % self.nativeVlan_num)
            self.vrs_tlan0[0]['vr_sess'].close()




    def lan_cisco3850_5_VLAN_LA_ALL_PORTS_allowed_config(self, interf, x, portchannel):
        # give interface - interf to find out match L3Switch port number or name.
        # give interface - x to find out the native vlan of that L3Switch port name.
        # give the portchannel number - portchannel
        for key in list(self.switch6_lan_appliance.keys()):
            if key == interf:
                self.switch1_interf = self.switch6_lan_appliance[key]
        self.step.genStep(" Following Appliance and Switch1 to change speed. ")
        self.step.genInfo(" Appliance interface = %s " % interf)
        self.step.genInfo(" Switch1 interface = %s " % self.switch1_interf)
        
        for key in list(self.cisco3850_5_native_vlan_Dic.keys()):
            if key == x:
                self.nativeVlan_num = self.cisco3850_5_native_vlan_Dic[key] 
        
        self.vr_names_tlan0 = self.lan_switch3
        if len(self.vr_names_tlan0) > 0:
            self.vrs_tlan0 = createSpecificVRInfo(self.vr_names_tlan0)   
            time.sleep(15)  
        
        self.vrs_tlan0[0]['vr_sess'].flush()
        self.switchInfo1 = self.vrs_tlan0[0]['vr_sess'].execute("config t\n")
        self.step.genInfo("interface %s\n" % self.switch1_interf)
        self.vrs_tlan0[0]['vr_sess'].execute("interface %s\n" % self.switch1_interf)
        self.step.genInfo("no switchport\n")
        self.vrs_tlan0[0]['vr_sess'].execute("no switchport\n")
        self.vrs_tlan0[0]['vr_sess'].close()

        for y1 in range(2):
            self.vr_names_tlan0 = self.lan_switch3
            if len(self.vr_names_tlan0) > 0:
                self.vrs_tlan0 = createSpecificVRInfo(self.vr_names_tlan0)   
                time.sleep(15) 
        
            self.switchInfo1 = self.vrs_tlan0[0]['vr_sess'].execute("config t\n")
            self.step.genInfo("interface %s\n" % self.switch1_interf)
            self.vrs_tlan0[0]['vr_sess'].execute("interface %s\n" % self.switch1_interf)
            self.step.genInfo("switchport\n")
            self.vrs_tlan0[0]['vr_sess'].execute("switchport\n")
            self.step.genInfo("switchport mode trunk\n")
            self.vrs_tlan0[0]['vr_sess'].execute("switchport mode trunk\n")
            self.step.genInfo("switchport trunk allowed vlan %s\n" % self.nativeVlan_num)
            self.vrs_tlan0[0]['vr_sess'].execute("switchport trunk allowed vlan %s\n" % self.nativeVlan_num)
            self.vrs_tlan0[0]['vr_sess'].execute("switchport trunk allowed vlan %s\n" % self.nativeVlan_num)
            self.step.genInfo("channel-group %s mode on\n" % portchannel)
            self.vrs_tlan0[0]['vr_sess'].execute("channel-group %s mode on\n" % portchannel)
            self.step.genInfo("no shut\n")
            self.vrs_tlan0[0]['vr_sess'].execute("no shut\n")
            self.vrs_tlan0[0]['vr_sess'].execute("no shut\n")
            self.vrs_tlan0[0]['vr_sess'].close()


    def wan_cisco3850_4_VLAN_LA_ALL_PORTS_allowed_config(self, interf, x, portchannel):
        # give interface - interf to find out match L3Switch port number or name.
        # give interface - x to find out the native vlan of that L3Switch port name.
        # give the portchannel number - portchannel
        for key in list(self.switch5_wan_appliance.keys()):
            if key == interf:
                self.switch1_interf = self.switch5_wan_appliance[key]
        self.step.genStep(" Following Appliance and Switch1 to change speed. ")
        self.step.genInfo(" Appliance interface = %s " % interf)
        self.step.genInfo(" Switch1 interface = %s " % self.switch1_interf)
        
        for key in list(self.cisco3850_4_native_vlan_Dic.keys()):
            if key == x:
                self.nativeVlan_num = self.cisco3850_4_native_vlan_Dic[key] 
        
        self.vr_names_tlan0 = self.wan_switch3
        if len(self.vr_names_tlan0) > 0:
            self.vrs_tlan0 = createSpecificVRInfo(self.vr_names_tlan0)   
            time.sleep(15)  
        
        self.vrs_tlan0[0]['vr_sess'].flush()
        self.switchInfo1 = self.vrs_tlan0[0]['vr_sess'].execute("config t\n")
        self.step.genInfo("interface %s\n" % self.switch1_interf)
        self.vrs_tlan0[0]['vr_sess'].execute("interface %s\n" % self.switch1_interf)
        self.step.genInfo("no switchport\n")
        self.vrs_tlan0[0]['vr_sess'].execute("no switchport\n")
        self.vrs_tlan0[0]['vr_sess'].close()

        for y1 in range(2):
            self.vr_names_tlan0 = self.wan_switch3
            if len(self.vr_names_tlan0) > 0:
                self.vrs_tlan0 = createSpecificVRInfo(self.vr_names_tlan0)   
                time.sleep(15) 
        
            self.switchInfo1 = self.vrs_tlan0[0]['vr_sess'].execute("config t\n")
            self.step.genInfo("interface %s\n" % self.switch1_interf)
            self.vrs_tlan0[0]['vr_sess'].execute("interface %s\n" % self.switch1_interf)
            self.step.genInfo("switchport\n")
            self.vrs_tlan0[0]['vr_sess'].execute("switchport\n")
            self.step.genInfo("switchport mode trunk\n")
            self.vrs_tlan0[0]['vr_sess'].execute("switchport mode trunk\n")
            self.step.genInfo("switchport trunk allowed vlan %s\n" % self.nativeVlan_num)
            self.vrs_tlan0[0]['vr_sess'].execute("switchport trunk allowed vlan %s\n" % self.nativeVlan_num)
            self.vrs_tlan0[0]['vr_sess'].execute("switchport trunk allowed vlan %s\n" % self.nativeVlan_num)
            self.step.genInfo("channel-group %s mode on\n" % portchannel)
            self.vrs_tlan0[0]['vr_sess'].execute("channel-group %s mode on\n" % portchannel)
            self.step.genInfo("no shut\n")
            self.vrs_tlan0[0]['vr_sess'].execute("no shut\n")
            self.vrs_tlan0[0]['vr_sess'].execute("no shut\n")
            self.vrs_tlan0[0]['vr_sess'].close()



    def wan_cisco3850_4_VLAN_ONLY_allowed_config(self, interf):
        # give interface - interf to find out match L3Switch port number or name.
        # give interface - x to find out the native vlan of that L3Switch port name.
        # give the portchannel number - portchannel
        for key in list(self.switch5_wan_appliance.keys()):
            if key == interf:
                self.switch1_interf = self.switch5_wan_appliance[key]
        self.step.genStep(" Following Appliance and Switch1 to change speed. ")
        self.step.genInfo(" Appliance interface = %s " % interf)
        self.step.genInfo(" Switch1 interface = %s " % self.switch1_interf)
        
        for key in list(self.cisco3850_4_native_vlan_Dic.keys()):
            if key == interf:
                self.nativeVlan_num = self.cisco3850_4_native_vlan_Dic[key] 
        
        self.vr_names_tlan0 = self.wan_switch3
        if len(self.vr_names_tlan0) > 0:
            self.vrs_tlan0 = createSpecificVRInfo(self.vr_names_tlan0)   
            time.sleep(15)  
        
        self.vrs_tlan0[0]['vr_sess'].flush()
        self.switchInfo1 = self.vrs_tlan0[0]['vr_sess'].execute("config t\n")
        self.step.genInfo("interface %s\n" % self.switch1_interf)
        self.vrs_tlan0[0]['vr_sess'].execute("interface %s\n" % self.switch1_interf)
        self.step.genInfo("no switchport\n")
        self.vrs_tlan0[0]['vr_sess'].execute("no switchport\n")
        self.vrs_tlan0[0]['vr_sess'].close()

        for y1 in range(2):
            self.vr_names_tlan0 = self.wan_switch3
            if len(self.vr_names_tlan0) > 0:
                self.vrs_tlan0 = createSpecificVRInfo(self.vr_names_tlan0)   
                time.sleep(15) 
        
            self.switchInfo1 = self.vrs_tlan0[0]['vr_sess'].execute("config t\n")
            self.step.genInfo("interface %s\n" % self.switch1_interf)
            self.vrs_tlan0[0]['vr_sess'].execute("interface %s\n" % self.switch1_interf)
            self.step.genInfo("switchport\n")
            self.vrs_tlan0[0]['vr_sess'].execute("switchport\n")
            self.step.genInfo("switchport mode trunk\n")
            self.vrs_tlan0[0]['vr_sess'].execute("switchport mode trunk\n")
            self.step.genInfo("switchport trunk allowed vlan %s\n" % self.nativeVlan_num)
            self.vrs_tlan0[0]['vr_sess'].execute("switchport trunk allowed vlan %s\n" % self.nativeVlan_num)
            self.vrs_tlan0[0]['vr_sess'].execute("switchport trunk allowed vlan %s\n" % self.nativeVlan_num)
            #self.step.genInfo("channel-group 1 mode on\n")
            #self.vrs_tlan0[0]['vr_sess'].execute("channel-group %s mode on\n" % portchannel)
            self.step.genInfo("no shut\n")
            self.vrs_tlan0[0]['vr_sess'].execute("no shut\n")
            self.vrs_tlan0[0]['vr_sess'].execute("no shut\n")
            self.vrs_tlan0[0]['vr_sess'].close()
    



    def lan_cisco3850_5_VLAN_ONLY_allowed_config(self, interf):
        # give interface - interf to find out match L3Switch port number or name.
        # give interface - x to find out the native vlan of that L3Switch port name.
        # give the portchannel number - portchannel
        for key in list(self.switch6_lan_appliance.keys()):
            if key == interf:
                self.switch1_interf = self.switch6_lan_appliance[key]
        self.step.genStep(" Following Appliance and Switch1 to change speed. ")
        self.step.genInfo(" Appliance interface = %s " % interf)
        self.step.genInfo(" Switch1 interface = %s " % self.switch1_interf)
        
        for key in list(self.cisco3850_5_native_vlan_Dic.keys()):
            if key == interf:
                self.nativeVlan_num = self.cisco3850_5_native_vlan_Dic[key] 
        
        self.vr_names_tlan0 = self.lan_switch3
        if len(self.vr_names_tlan0) > 0:
            self.vrs_tlan0 = createSpecificVRInfo(self.vr_names_tlan0)   
            time.sleep(15)  
        
        self.vrs_tlan0[0]['vr_sess'].flush()
        self.switchInfo1 = self.vrs_tlan0[0]['vr_sess'].execute("config t\n")
        self.step.genInfo("interface %s\n" % self.switch1_interf)
        self.vrs_tlan0[0]['vr_sess'].execute("interface %s\n" % self.switch1_interf)
        self.step.genInfo("no switchport\n")
        self.vrs_tlan0[0]['vr_sess'].execute("no switchport\n")
        self.vrs_tlan0[0]['vr_sess'].close()
        for y1 in range(2):
            self.vr_names_tlan0 = self.lan_switch3
            if len(self.vr_names_tlan0) > 0:
                self.vrs_tlan0 = createSpecificVRInfo(self.vr_names_tlan0)   
                time.sleep(15) 
        
            self.switchInfo1 = self.vrs_tlan0[0]['vr_sess'].execute("config t\n")
            self.step.genInfo("interface %s\n" % self.switch1_interf)
            self.vrs_tlan0[0]['vr_sess'].execute("interface %s\n" % self.switch1_interf)
            self.step.genInfo("switchport\n")
            self.vrs_tlan0[0]['vr_sess'].execute("switchport\n")
            self.step.genInfo("switchport mode trunk\n")
            self.vrs_tlan0[0]['vr_sess'].execute("switchport mode trunk\n")
            self.step.genInfo("switchport trunk allowed vlan %s\n" % self.nativeVlan_num)
            self.vrs_tlan0[0]['vr_sess'].execute("switchport trunk allowed vlan %s\n" % self.nativeVlan_num)
            self.vrs_tlan0[0]['vr_sess'].execute("switchport trunk allowed vlan %s\n" % self.nativeVlan_num)
            #self.step.genInfo("channel-group 1 mode on\n")
            #self.vrs_tlan0[0]['vr_sess'].execute("channel-group %s mode on\n" % portchannel)
            self.step.genInfo("no shut\n")
            self.vrs_tlan0[0]['vr_sess'].execute("no shut\n")
            self.vrs_tlan0[0]['vr_sess'].execute("no shut\n")
            self.vrs_tlan0[0]['vr_sess'].close()
            
   
    def lan_cisco3850_5_VLAN_LA_allowed_config(self, interf, portchannel):
        # give interface - interf to find out match L3Switch port number or name.
        # give interface - x to find out the native vlan of that L3Switch port name.
        # give the portchannel number - portchannel
        for key in list(self.switch6_lan_appliance.keys()):
            if key == interf:
                self.switch1_interf = self.switch6_lan_appliance[key]
        self.step.genStep(" Following Appliance and Switch1 to change speed. ")
        self.step.genInfo(" Appliance interface = %s " % interf)
        self.step.genInfo(" Switch1 interface = %s " % self.switch1_interf)
        
        for key in list(self.cisco3850_5_native_vlan_Dic.keys()):
            if key == interf:
                self.nativeVlan_num = self.cisco3850_5_native_vlan_Dic[key] 
        
        self.vr_names_tlan0 = self.lan_switch3
        if len(self.vr_names_tlan0) > 0:
            self.vrs_tlan0 = createSpecificVRInfo(self.vr_names_tlan0)   
            time.sleep(15)  
        
        self.vrs_tlan0[0]['vr_sess'].flush()
        self.switchInfo1 = self.vrs_tlan0[0]['vr_sess'].execute("config t\n")
        self.step.genInfo("interface %s\n" % self.switch1_interf)
        self.vrs_tlan0[0]['vr_sess'].execute("interface %s\n" % self.switch1_interf)
        self.step.genInfo("no switchport\n")
        self.vrs_tlan0[0]['vr_sess'].execute("no switchport\n")
        self.vrs_tlan0[0]['vr_sess'].close()

        for y1 in range(2):
            self.vr_names_tlan0 = self.lan_switch3
            if len(self.vr_names_tlan0) > 0:
                self.vrs_tlan0 = createSpecificVRInfo(self.vr_names_tlan0)   
                time.sleep(15) 
        
            self.switchInfo1 = self.vrs_tlan0[0]['vr_sess'].execute("config t\n")
            self.step.genInfo("interface %s\n" % self.switch1_interf)
            self.vrs_tlan0[0]['vr_sess'].execute("interface %s\n" % self.switch1_interf)
            self.step.genInfo("switchport\n")
            self.vrs_tlan0[0]['vr_sess'].execute("switchport\n")
            self.step.genInfo("switchport mode trunk\n")
            self.vrs_tlan0[0]['vr_sess'].execute("switchport mode trunk\n")
            self.step.genInfo("switchport trunk allowed vlan %s\n" % self.nativeVlan_num)
            self.vrs_tlan0[0]['vr_sess'].execute("switchport trunk allowed vlan %s\n" % self.nativeVlan_num)
            self.vrs_tlan0[0]['vr_sess'].execute("switchport trunk allowed vlan %s\n" % self.nativeVlan_num)
            self.step.genInfo("channel-group 1 mode on\n")
            self.vrs_tlan0[0]['vr_sess'].execute("channel-group %s mode on\n" % portchannel)
            self.step.genInfo("no shut\n")
            self.vrs_tlan0[0]['vr_sess'].execute("no shut\n")
            self.vrs_tlan0[0]['vr_sess'].execute("no shut\n")
            self.vrs_tlan0[0]['vr_sess'].close()
    

    def wan_cisco3850_4_VLAN_LA_allowed_config(self, interf, portchannel):
        # give interface - interf to find out match L3Switch port number or name.
        # give interface - x to find out the native vlan of that L3Switch port name.
        # give the portchannel number - portchannel
        for key in list(self.switch5_wan_appliance.keys()):
            if key == interf:
                self.switch1_interf = self.switch5_wan_appliance[key]
        self.step.genStep(" Following Appliance and Switch1 to change speed. ")
        self.step.genInfo(" Appliance interface = %s " % interf)
        self.step.genInfo(" Switch1 interface = %s " % self.switch1_interf)
        
        for key in list(self.cisco3850_4_native_vlan_Dic.keys()):
            if key == interf:
                self.nativeVlan_num = self.cisco3850_4_native_vlan_Dic[key] 
        
        self.vr_names_tlan0 = self.wan_switch3
        if len(self.vr_names_tlan0) > 0:
            self.vrs_tlan0 = createSpecificVRInfo(self.vr_names_tlan0)   
            time.sleep(15)  
        
        self.vrs_tlan0[0]['vr_sess'].flush()
        self.switchInfo1 = self.vrs_tlan0[0]['vr_sess'].execute("config t\n")
        self.step.genInfo("interface %s\n" % self.switch1_interf)
        self.vrs_tlan0[0]['vr_sess'].execute("interface %s\n" % self.switch1_interf)
        self.step.genInfo("no switchport\n")
        self.vrs_tlan0[0]['vr_sess'].execute("no switchport\n")
        self.vrs_tlan0[0]['vr_sess'].close()

        for y1 in range(2):
            self.vr_names_tlan0 = self.wan_switch3
            if len(self.vr_names_tlan0) > 0:
                self.vrs_tlan0 = createSpecificVRInfo(self.vr_names_tlan0)   
                time.sleep(15) 
        
            self.switchInfo1 = self.vrs_tlan0[0]['vr_sess'].execute("config t\n")
            self.step.genInfo("interface %s\n" % self.switch1_interf)
            self.vrs_tlan0[0]['vr_sess'].execute("interface %s\n" % self.switch1_interf)
            self.step.genInfo("switchport\n")
            self.vrs_tlan0[0]['vr_sess'].execute("switchport\n")
            self.step.genInfo("switchport mode trunk\n")
            self.vrs_tlan0[0]['vr_sess'].execute("switchport mode trunk\n")
            self.step.genInfo("switchport trunk allowed vlan %s\n" % self.nativeVlan_num)
            self.vrs_tlan0[0]['vr_sess'].execute("switchport trunk allowed vlan %s\n" % self.nativeVlan_num)
            self.vrs_tlan0[0]['vr_sess'].execute("switchport trunk allowed vlan %s\n" % self.nativeVlan_num)
            self.step.genInfo("channel-group 1 mode on\n")
            self.vrs_tlan0[0]['vr_sess'].execute("channel-group %s mode on\n" % portchannel)
            self.step.genInfo("no shut\n")
            self.vrs_tlan0[0]['vr_sess'].execute("no shut\n")
            self.vrs_tlan0[0]['vr_sess'].execute("no shut\n")
            self.vrs_tlan0[0]['vr_sess'].close()
    





    def wan_cisco3850_4_multiport_link_aggregation(self, interf):
        for key in list(self.cisco3850_4_port_origin_config_dic1.keys()):
            if key == interf:
                self.origin_all = self.cisco3850_4_port_origin_config_dic1[key]
        
        for y1 in range(2):
            self.vr_names_tlan0 = self.wan_switch3
            if len(self.vr_names_tlan0) > 0:
                self.vrs_tlan0 = createSpecificVRInfo(self.vr_names_tlan0)   
                time.sleep(15)  
        
            self.vrs_tlan0[0]['vr_sess'].flush()
            self.switchInfo1 = self.vrs_tlan0[0]['vr_sess'].execute("config t\n")
            self.step.genInfo("interface %s\n" % self.origin_all[0])
            self.vrs_tlan0[0]['vr_sess'].execute("interface %s\n" % self.origin_all[0])
            self.step.genInfo("no switchport\n")
            self.vrs_tlan0[0]['vr_sess'].execute("no switchport\n")
            
            
            for a1 in self.wan_cisco3850_4_portchannel1:
                self.step.genInfo("%s\n" % a1)
                self.vrs_tlan0[0]['vr_sess'].execute("%s\n" % a1)
                self.vrs_tlan0[0]['vr_sess'].execute("%s\n" % a1)
                self.vrs_tlan0[0]['vr_sess'].execute("%s\n" % a1)  
                time.sleep(5)
            
            self.step.genInfo("no shut")
            self.vrs_tlan0[0]['vr_sess'].execute("no shut\n")    
            time.sleep(5)
            self.vrs_tlan0[0]['vr_sess'].execute("no shut\n")             
            self.vrs_tlan0[0]['vr_sess'].close()


    def lan_cisco3850_5_port_dynamic_yes_MULTI_Members_link_aggregation(self, interf, portchannelnumber):
        # config all ports in cisco3850_5 are in same port-channel LAN0
        for key in list(self.cisco3850_5_port_origin_config_dic1.keys()):
            if key == interf:
                self.origin_all = self.cisco3850_5_port_origin_config_dic1[key]
                
        for key in list(self.cisco3850_5_port_origin_config_dic1.keys()):
            if key == "lan0":
                self.wan0_origin_all = self.cisco3850_5_port_origin_config_dic1[key]        
                
        
        for y1 in range(2):
            self.vr_names_tlan0 = self.lan_switch3
            if len(self.vr_names_tlan0) > 0:
                self.vrs_tlan0 = createSpecificVRInfo(self.vr_names_tlan0)   
                time.sleep(15)  
        
            self.vrs_tlan0[0]['vr_sess'].flush()
            self.switchInfo1 = self.vrs_tlan0[0]['vr_sess'].execute("config t\n")
            self.step.genInfo("interface %s\n" % self.origin_all[0])
            self.vrs_tlan0[0]['vr_sess'].execute("interface %s\n" % self.origin_all[0])
            self.step.genInfo("no switchport\n")
            self.vrs_tlan0[0]['vr_sess'].execute("no switchport\n")
            self.step.genInfo("no switchport\n")
            self.vrs_tlan0[0]['vr_sess'].execute("no switchport\n")
            
            for a1 in self.wan0_origin_all[1::]:
                self.step.genInfo("%s\n" % a1)
                self.vrs_tlan0[0]['vr_sess'].execute("%s\n" % a1)
                self.vrs_tlan0[0]['vr_sess'].execute("%s\n" % a1)
                self.vrs_tlan0[0]['vr_sess'].execute("%s\n" % a1)  
                time.sleep(5)
            self.step.genInfo("channel-group %s mode on\n" % portchannelnumber)
            self.vrs_tlan0[0]['vr_sess'].execute("channel-group %s mode on\n" % portchannelnumber)
            self.vrs_tlan0[0]['vr_sess'].execute("channel-group %s mode on\n" % portchannelnumber)
            
            self.step.genInfo("no shut")
            self.vrs_tlan0[0]['vr_sess'].execute("no shut\n")    
            time.sleep(5)
            self.vrs_tlan0[0]['vr_sess'].execute("no shut\n")             
            self.vrs_tlan0[0]['vr_sess'].close()


    def wan_cisco3850_4_port_dynamic_yes_MULTI_Members_link_aggregation(self, interf, portchannelnumber):
        for key in list(self.cisco3850_4_port_origin_config_dic1.keys()):
            if key == interf:
                self.origin_all = self.cisco3850_4_port_origin_config_dic1[key]
                
        for key in list(self.cisco3850_4_port_origin_config_dic1.keys()):
            if key == "wan0":
                self.wan0_origin_all = self.cisco3850_4_port_origin_config_dic1[key]        
                
        
        for y1 in range(2):
            self.vr_names_tlan0 = self.wan_switch3
            if len(self.vr_names_tlan0) > 0:
                self.vrs_tlan0 = createSpecificVRInfo(self.vr_names_tlan0)   
                time.sleep(15)  
        
            self.vrs_tlan0[0]['vr_sess'].flush()
            self.switchInfo1 = self.vrs_tlan0[0]['vr_sess'].execute("config t\n")
            self.step.genInfo("interface %s\n" % self.origin_all[0])
            self.vrs_tlan0[0]['vr_sess'].execute("interface %s\n" % self.origin_all[0])
            self.step.genInfo("no switchport\n")
            self.vrs_tlan0[0]['vr_sess'].execute("no switchport\n")
            self.step.genInfo("no switchport\n")
            self.vrs_tlan0[0]['vr_sess'].execute("no switchport\n")
            
            for a1 in self.wan0_origin_all[1::]:
                self.step.genInfo("%s\n" % a1)
                self.vrs_tlan0[0]['vr_sess'].execute("%s\n" % a1)
                self.vrs_tlan0[0]['vr_sess'].execute("%s\n" % a1)
                self.vrs_tlan0[0]['vr_sess'].execute("%s\n" % a1)  
                time.sleep(5)
            self.step.genInfo("channel-group %s mode on\n" % portchannelnumber)
            self.vrs_tlan0[0]['vr_sess'].execute("channel-group %s mode on\n" % portchannelnumber)
            self.vrs_tlan0[0]['vr_sess'].execute("channel-group %s mode on\n" % portchannelnumber)
            
            self.step.genInfo("no shut")
            self.vrs_tlan0[0]['vr_sess'].execute("no shut\n")    
            time.sleep(5)
            self.vrs_tlan0[0]['vr_sess'].execute("no shut\n")             
            self.vrs_tlan0[0]['vr_sess'].close()


    def lan_cisco3850_5_port_dynamic_yes_link_aggregation(self, interf, portchannelnumber):
        for key in list(self.cisco3850_5_port_origin_config_dic1.keys()):
            if key == interf:
                self.origin_all = self.cisco3850_5_port_origin_config_dic1[key]
        
        for y1 in range(2):
            self.vr_names_tlan0 = self.lan_switch3
            if len(self.vr_names_tlan0) > 0:
                self.vrs_tlan0 = createSpecificVRInfo(self.vr_names_tlan0)   
                time.sleep(15)  
        
            self.vrs_tlan0[0]['vr_sess'].flush()
            self.switchInfo1 = self.vrs_tlan0[0]['vr_sess'].execute("config t\n")
            self.step.genInfo("interface %s\n" % self.origin_all[0])
            self.vrs_tlan0[0]['vr_sess'].execute("interface %s\n" % self.origin_all[0])
            self.step.genInfo("no switchport\n")
            self.vrs_tlan0[0]['vr_sess'].execute("no switchport\n")
            self.step.genInfo("no switchport\n")
            self.vrs_tlan0[0]['vr_sess'].execute("no switchport\n")
            
            for a1 in self.origin_all[1::]:
                self.step.genInfo("%s\n" % a1)
                self.vrs_tlan0[0]['vr_sess'].execute("%s\n" % a1)
                self.vrs_tlan0[0]['vr_sess'].execute("%s\n" % a1)
                self.vrs_tlan0[0]['vr_sess'].execute("%s\n" % a1)  
                time.sleep(5)
            self.step.genInfo("channel-group %s mode on\n" % portchannelnumber)
            self.vrs_tlan0[0]['vr_sess'].execute("channel-group %s mode on\n" % portchannelnumber)
            self.vrs_tlan0[0]['vr_sess'].execute("channel-group %s mode on\n" % portchannelnumber)
            self.vrs_tlan0[0]['vr_sess'].execute("channel-group %s mode on\n" % portchannelnumber)
            
            self.step.genInfo("no shut")
            self.vrs_tlan0[0]['vr_sess'].execute("no shut\n")    
            time.sleep(5)
            self.vrs_tlan0[0]['vr_sess'].execute("no shut\n")             
            self.vrs_tlan0[0]['vr_sess'].close()


    def wan_cisco3850_4_port_dynamic_yes_link_aggregation(self, interf, portchannelnumber):
        for key in list(self.cisco3850_4_port_origin_config_dic1.keys()):
            if key == interf:
                self.origin_all = self.cisco3850_4_port_origin_config_dic1[key]
        
        for y1 in range(2):
            self.vr_names_tlan0 = self.wan_switch3
            if len(self.vr_names_tlan0) > 0:
                self.vrs_tlan0 = createSpecificVRInfo(self.vr_names_tlan0)   
                time.sleep(15)  
        
            self.vrs_tlan0[0]['vr_sess'].flush()
            self.switchInfo1 = self.vrs_tlan0[0]['vr_sess'].execute("config t\n")
            self.step.genInfo("interface %s\n" % self.origin_all[0])
            self.vrs_tlan0[0]['vr_sess'].execute("interface %s\n" % self.origin_all[0])
            self.step.genInfo("no switchport\n")
            self.vrs_tlan0[0]['vr_sess'].execute("no switchport\n")
            self.step.genInfo("no switchport\n")
            self.vrs_tlan0[0]['vr_sess'].execute("no switchport\n")
            
            for a1 in self.origin_all[1::]:
                self.step.genInfo("%s\n" % a1)
                self.vrs_tlan0[0]['vr_sess'].execute("%s\n" % a1)
                self.vrs_tlan0[0]['vr_sess'].execute("%s\n" % a1)
                self.vrs_tlan0[0]['vr_sess'].execute("%s\n" % a1)  
                time.sleep(5)
            self.step.genInfo("channel-group %s mode on\n" % portchannelnumber)
            self.vrs_tlan0[0]['vr_sess'].execute("channel-group %s mode on\n" % portchannelnumber)
            self.vrs_tlan0[0]['vr_sess'].execute("channel-group %s mode on\n" % portchannelnumber)
            self.vrs_tlan0[0]['vr_sess'].execute("channel-group %s mode on\n" % portchannelnumber)
            
            self.step.genInfo("no shut")
            self.vrs_tlan0[0]['vr_sess'].execute("no shut\n")    
            time.sleep(5)
            self.vrs_tlan0[0]['vr_sess'].execute("no shut\n")             
            self.vrs_tlan0[0]['vr_sess'].close()



    def wan_cisco3850_4_port_origin_yes_link_aggregation(self, interf):
        for key in list(self.cisco3850_4_port_origin_config_dic1.keys()):
            if key == interf:
                self.origin_all = self.cisco3850_4_port_origin_config_dic1[key]
        
        for y1 in range(2):
            self.vr_names_tlan0 = self.wan_switch3
            if len(self.vr_names_tlan0) > 0:
                self.vrs_tlan0 = createSpecificVRInfo(self.vr_names_tlan0)   
                time.sleep(15)  
        
            self.vrs_tlan0[0]['vr_sess'].flush()
            self.switchInfo1 = self.vrs_tlan0[0]['vr_sess'].execute("config t\n")
            self.step.genInfo("interface %s\n" % self.origin_all[0])
            self.vrs_tlan0[0]['vr_sess'].execute("interface %s\n" % self.origin_all[0])
            
            for a1 in self.origin_all[1::]:
                self.step.genInfo("%s\n" % a1)
                self.vrs_tlan0[0]['vr_sess'].execute("%s\n" % a1)
                self.vrs_tlan0[0]['vr_sess'].execute("%s\n" % a1)
                self.vrs_tlan0[0]['vr_sess'].execute("%s\n" % a1)  
                time.sleep(5)
            self.step.genInfo("%s\n" % self.wan_cisco3850_4_portchannel1[-1])
            self.vrs_tlan0[0]['vr_sess'].execute("%s\n" % self.wan_cisco3850_4_portchannel1[-1])
            self.vrs_tlan0[0]['vr_sess'].execute("%s\n" % self.wan_cisco3850_4_portchannel1[-1])
            
            self.step.genInfo("no shut")
            self.vrs_tlan0[0]['vr_sess'].execute("no shut\n")    
            time.sleep(5)
            self.vrs_tlan0[0]['vr_sess'].execute("no shut\n")             
            self.vrs_tlan0[0]['vr_sess'].close()


    def lan_cisco3850_5_port_origin_yes_VLAN_link_aggregation(self, interf):
        for key in list(self.cisco3850_5_port_origin_config_dic1.keys()):
            if key == interf:
                self.origin_all = self.cisco3850_5_port_origin_config_dic1[key]
        
        for y1 in range(2):
            self.vr_names_tlan0 = self.lan_switch3
            if len(self.vr_names_tlan0) > 0:
                self.vrs_tlan0 = createSpecificVRInfo(self.vr_names_tlan0)   
                time.sleep(15)  
        
            self.vrs_tlan0[0]['vr_sess'].flush()
            self.switchInfo1 = self.vrs_tlan0[0]['vr_sess'].execute("config t\n")
            self.step.genInfo("interface %s\n" % self.origin_all[0])
            self.vrs_tlan0[0]['vr_sess'].execute("interface %s\n" % self.origin_all[0])
            self.step.genInfo("no switchport\n")
            self.vrs_tlan0[0]['vr_sess'].execute("no switchport\n")
            
            
            for a1 in self.cisco3850_5_VLAN_portchannel1:
                self.step.genInfo("%s\n" % a1)
                self.vrs_tlan0[0]['vr_sess'].execute("%s\n" % a1)
                self.vrs_tlan0[0]['vr_sess'].execute("%s\n" % a1)
                self.vrs_tlan0[0]['vr_sess'].execute("%s\n" % a1)  
                time.sleep(5)
            
            self.step.genInfo("no shut")
            self.vrs_tlan0[0]['vr_sess'].execute("no shut\n")    
            time.sleep(5)
            self.vrs_tlan0[0]['vr_sess'].execute("no shut\n")             
            self.vrs_tlan0[0]['vr_sess'].close()



    def lan_cisco3850_5_multiport_link_aggregation(self, interf):
        for key in list(self.cisco3850_5_port_origin_config_dic1.keys()):
            if key == interf:
                self.origin_all = self.cisco3850_5_port_origin_config_dic1[key]
        
        for y1 in range(2):
            self.vr_names_tlan0 = self.lan_switch3
            if len(self.vr_names_tlan0) > 0:
                self.vrs_tlan0 = createSpecificVRInfo(self.vr_names_tlan0)   
                time.sleep(15)  
        
            self.vrs_tlan0[0]['vr_sess'].flush()
            self.switchInfo1 = self.vrs_tlan0[0]['vr_sess'].execute("config t\n")
            self.step.genInfo("interface %s\n" % self.origin_all[0])
            self.vrs_tlan0[0]['vr_sess'].execute("interface %s\n" % self.origin_all[0])
            self.step.genInfo("no switchport\n")
            self.vrs_tlan0[0]['vr_sess'].execute("no switchport\n")
            
            
            for a1 in self.lan_cisco3850_5_portchannel1:
                self.step.genInfo("%s\n" % a1)
                self.vrs_tlan0[0]['vr_sess'].execute("%s\n" % a1)
                self.vrs_tlan0[0]['vr_sess'].execute("%s\n" % a1)
                self.vrs_tlan0[0]['vr_sess'].execute("%s\n" % a1)  
                time.sleep(5)
            
            self.step.genInfo("no shut")
            self.vrs_tlan0[0]['vr_sess'].execute("no shut\n")    
            time.sleep(5)
            self.vrs_tlan0[0]['vr_sess'].execute("no shut\n")             
            self.vrs_tlan0[0]['vr_sess'].close()



    def lan_cisco3850_5_port_origin_yes_link_aggregation(self, interf):
        for key in list(self.cisco3850_5_port_origin_config_dic1.keys()):
            if key == interf:
                self.origin_all = self.cisco3850_5_port_origin_config_dic1[key]
        
        for y1 in range(2):
            self.vr_names_tlan0 = self.lan_switch3
            if len(self.vr_names_tlan0) > 0:
                self.vrs_tlan0 = createSpecificVRInfo(self.vr_names_tlan0)   
                time.sleep(15)  
        
            self.vrs_tlan0[0]['vr_sess'].flush()
            self.switchInfo1 = self.vrs_tlan0[0]['vr_sess'].execute("config t\n")
            self.step.genInfo("interface %s\n" % self.origin_all[0])
            self.vrs_tlan0[0]['vr_sess'].execute("interface %s\n" % self.origin_all[0])
            
            for a1 in self.origin_all[1::]:
                self.step.genInfo("%s\n" % a1)
                self.vrs_tlan0[0]['vr_sess'].execute("%s\n" % a1)
                self.vrs_tlan0[0]['vr_sess'].execute("%s\n" % a1)
                self.vrs_tlan0[0]['vr_sess'].execute("%s\n" % a1)  
                time.sleep(5)
            self.step.genInfo("%s\n" % self.lan_cisco3850_5_portchannel1[-1])
            self.vrs_tlan0[0]['vr_sess'].execute("%s\n" % self.lan_cisco3850_5_portchannel1[-1])
            self.vrs_tlan0[0]['vr_sess'].execute("%s\n" % self.lan_cisco3850_5_portchannel1[-1])
            
            self.step.genInfo("no shut")
            self.vrs_tlan0[0]['vr_sess'].execute("no shut\n")    
            time.sleep(5)
            self.vrs_tlan0[0]['vr_sess'].execute("no shut\n")             
            self.vrs_tlan0[0]['vr_sess'].close()



    def L3Switch_delete_port_channel(self, L3switch, x, portchannel):
        if L3switch == self.lan_switch3:
            self.step.genInfo(self.cisco3850_5_ip_Dic)
            for key in list(self.cisco3850_5_ip_Dic.keys()):
                if key == x:
                    self.nativeVlan_ip = self.cisco3850_5_ip_Dic[key]
            self.step.genInfo(" nativeVlan_ip = %s" % self.nativeVlan_ip)  
            self.step.genInfo(self.cisco3850_5_native_vlan_Dic)       
            for key in list(self.cisco3850_5_native_vlan_Dic.keys()):
                if key == x:
                    self.nativeVlan_num = self.cisco3850_5_native_vlan_Dic[key]            
            self.step.genInfo(" inside cisco3850_5_config_ip_native_vlan - nativeVlan_num = %s" % self.nativeVlan_num)
            
        elif L3switch == self.wan_switch3:            
            self.step.genInfo(self.cisco3850_4_ip_Dic)
            for key in list(self.cisco3850_4_ip_Dic.keys()):
                if key == x:
                    self.nativeVlan_ip = self.cisco3850_4_ip_Dic[key]
            self.step.genInfo(" nativeVlan_ip = %s" % self.nativeVlan_ip)  
            self.step.genInfo(self.cisco3850_4_native_vlan_Dic)       
            for key in list(self.cisco3850_4_native_vlan_Dic.keys()):
                if key == x:
                    self.nativeVlan_num = self.cisco3850_4_native_vlan_Dic[key]            
            self.step.genInfo(" inside cisco3850_4_config_ip_native_vlan - nativeVlan_num = %s" % self.nativeVlan_num)
        
        if L3switch == self.wan_switch2:
            self.vr_names = self.wan_switch2
            if len(self.vr_names) > 0:
                self.vrs = createSpecificVRInfo(self.vr_names)   
            
        elif L3switch == self.lan_switch2:
            self.vr_names = self.lan_switch2
            if len(self.vr_names) > 0:
                self.vrs = createSpecificVRInfo(self.vr_names) 
                
        elif L3switch == self.wan_switch3:
            self.vr_names = self.wan_switch3
            if len(self.vr_names) > 0:
                self.vrs = createSpecificVRInfo(self.vr_names)   
                
        elif L3switch == self.lan_switch3:
            self.vr_names = self.lan_switch3
            if len(self.vr_names) > 0:
                self.vrs = createSpecificVRInfo(self.vr_names)   
        else:
            pass        
        
         
        #for a1 in range(2):
        self.vrs[0]['vr_sess'].flush() 
        #self.vrs[0]['vr_sess'].execute("enable \n")
        self.step.genInfo("config t \n")
        self.vrs[0]['vr_sess'].execute("config t \n")  
        self.step.genInfo("no interface %s \n" % portchannel)
        self.vrs[0]['vr_sess'].execute("no interface %s \n" % portchannel)
        self.vrs[0]['vr_sess'].execute("no interface %s \n" % portchannel)
        self.step.genInfo("no shut\n")
        self.vrs[0]['vr_sess'].execute("no shut\n")
        self.vrs[0]['vr_sess'].execute("no shut\n")
        self.vrs[0]['vr_sess'].close()
        time.sleep(5)                            
    





    def L3Switch_vlan_admin_action(self, L3switch, x, action):
        self.step.genInfo(self.cisco3850_5_ip_Dic)
        for key in list(self.cisco3850_5_ip_Dic.keys()):
            if key == x:
                self.nativeVlan_ip = self.cisco3850_5_ip_Dic[key]
        self.step.genInfo(" nativeVlan_ip = %s" % self.nativeVlan_ip)  
        self.step.genInfo(self.cisco3850_5_native_vlan_Dic)       
        for key in list(self.cisco3850_5_native_vlan_Dic.keys()):
            if key == x:
                self.nativeVlan_num = self.cisco3850_5_native_vlan_Dic[key]            
        self.step.genInfo(" inside cisco3850_5_config_ip_native_vlan - nativeVlan_num = %s" % self.nativeVlan_num)        
        
        
        if L3switch == self.wan_switch2:
            self.vr_names = self.wan_switch2
            if len(self.vr_names) > 0:
                self.vrs = createSpecificVRInfo(self.vr_names)   
            
        elif L3switch == self.lan_switch2:
            self.vr_names = self.lan_switch2
            if len(self.vr_names) > 0:
                self.vrs = createSpecificVRInfo(self.vr_names) 
                
        elif L3switch == self.wan_switch3:
            self.vr_names = self.wan_switch3
            if len(self.vr_names) > 0:
                self.vrs = createSpecificVRInfo(self.vr_names)   
                
        elif L3switch == self.lan_switch3:
            self.vr_names = self.lan_switch3
            if len(self.vr_names) > 0:
                self.vrs = createSpecificVRInfo(self.vr_names)   
        else:
            pass        
        
         
        #for a1 in range(2):
        self.vrs[0]['vr_sess'].flush() 
        #self.vrs[0]['vr_sess'].execute("enable \n")
        self.step.genInfo("config t \n")
        self.vrs[0]['vr_sess'].execute("config t \n")  
        self.step.genInfo("interface vlan%s \n" % self.nativeVlan_num)
        self.vrs[0]['vr_sess'].execute("interface vlan%s \n" % self.nativeVlan_num)
        self.step.genInfo("%s\n" % action)
        self.vrs[0]['vr_sess'].execute("%s\n" % action)
        self.vrs[0]['vr_sess'].execute("%s\n" % action)
        self.vrs[0]['vr_sess'].close()
        time.sleep(5)                        









    def cisco3850_VLAN_admin_action(self, L3switch, x, action):        
        if L3switch == self.wan_switch2:
            self.vr_names = self.wan_switch2
            if len(self.vr_names) > 0:
                self.vrs = createSpecificVRInfo(self.vr_names)   
            
        elif L3switch == self.lan_switch2:
            self.vr_names = self.lan_switch2
            if len(self.vr_names) > 0:
                self.vrs = createSpecificVRInfo(self.vr_names) 
                
        elif L3switch == self.wan_switch3:
            self.vr_names = self.wan_switch3
            if len(self.vr_names) > 0:
                self.vrs = createSpecificVRInfo(self.vr_names)   
                
        elif L3switch == self.lan_switch3:
            self.vr_names = self.lan_switch3
            if len(self.vr_names) > 0:
                self.vrs = createSpecificVRInfo(self.vr_names)   
        else:
            pass
 
        self.vrs[0]['vr_sess'].execute("config t\n")
        self.step.genInfo("interface %s\n" % x)
        self.out1 = self.vrs[0]['vr_sess'].execute("interface %s\n" % x)
        self.out1 = self.vrs[0]['vr_sess'].execute("interface %s\n" % x)
        self.step.genInfo("%s\n" % action)
        self.out1 = self.vrs[0]['vr_sess'].execute("%s\n" % action)
        self.out1 = self.vrs[0]['vr_sess'].execute("%s\n" % action)
        self.vrs[0]['vr_sess'].close()
        time.sleep(15)
        
        
    
    def Cleanup_appliances_switches(self):
        self.gmsrest.removeApplyOverlay()
        self.gmsrest.delOverlays()
        if self.use_cisco_3850_4_wan == "yes" and self.use_cisco_3850_5_lan == "yes":

            for b in self.justwan:
                self.wan_cisco3850_4_port_origin_no_link_aggregation(b)
            for a in self.justlan:
                self.lan_cisco3850_5_port_origin_no_link_aggregation(a) 
                
            self.clean_static_route_at_L3switch(self.wan_switch3)
            self.clean_static_route_at_L3switch(self.lan_switch3)
            
            self.L3Switch_delete_port_channel(self.lan_switch3, "lan0", "port-channel 1")
            self.L3Switch_delete_port_channel(self.wan_switch3, "wan0", "port-channel 1")
             
            self.delete_cisco3850_5_vlan()
            self.delete_cisco3850_4_vlan()            
     
        elif self.use_nexus_twan == "yes" and self.use_arista_tlan == "yes":
            pass
  
        elif self.use_cisco_3850P_wan == "yes" and self.use_cisco_3850N_lan == "yes":
            pass        
    
    
    
   
    def check_version_92(self):
        '''
        self.verS = 0
        for a in range(20):
            self.out1 = self.spsessions[0].execute("show version concise", timeout=300)
            self.step.genInfo(self.out1)
            self.m1 = re.search("ECOS (.*)", self.out1)
            if self.m1 != None:
                self.getversion = self.m1.group(1)
                break
            else:
                time.sleep(5)
            
        self.step.genInfo(" getversion = %s" % self.getversion)
        self.out2 = self.getversion.split('_')
        self.step.genInfo("out2 = %s" % self.out2)
     
        self.out3 = self.out2[0].split('.')
        self.step.genInfo("out3 = %s" % self.out3)
        if int(self.out3[0]) >= 9 and int(self.out3[1]) > 1:
            self.verS = 1
        else:
            self.verS = 0 
        '''
        self.verS = 1            
        return self.verS
   
    
    
    
    
    def get_lan_label_id(self,labelname):
        out2 = applianceGetBySp(RestURL.DEPLOYMENT, self.sps[0])       
        self.step.genInfo(json.dumps(out2, indent=4))
                
        self.lan_all_labels = out2["sysConfig"]["ifLabels"]["lan"]
        self.step.genInfo(json.dumps(self.lan_all_labels,indent=4))
                
        for a in self.lan_all_labels:
            for key in list(a.keys()):
                if key == "name":
                    if a[key] == labelname:
                        self.labelname_id = a["id"]
                        self.step.genInfo(" %s_id = %s" % (labelname, self.labelname_id))    
                        break
        return self.labelname_id
        

    def ping_in_nexus_L3Switch(self, pingsource, pingdest):
        self.vr_names = self.wan_switch1
        if len(self.vr_names) > 0:
            self.vrs = createSpecificVRInfo(self.vr_names)  
                    
        self.step.genInfo("ping %s source %s count 6000\n" % (pingdest, pingsource))
        time.sleep(5)
        self.vrs[0]['vr_sess'].flush()
        self.vrs[0]['vr_sess'].execute("\n")
        self.vrs[0]['vr_sess'].execute("enable\n")
        self.out1 = self.vrs[0]['vr_sess'].execute("ping %s source %s count 6000\n" % (pingdest, pingsource))
        self.step.genInfo("ping %s source %s count 600000\n" % (pingdest, pingsource))
        self.out1 = self.vrs[0]['vr_sess'].execute("ping %s source %s count 6000\n" % (pingdest, pingsource))
        self.vrs[0]['vr_sess'].close()
        time.sleep(15)
       





    def ping_in_arista_L3Switch(self, pingsource, pingdest):
        self.vr_names = self.lan_switch1
        if len(self.vr_names) > 0:
            self.vrs = createSpecificVRInfo_1(self.vr_names)  
                    
        self.step.genInfo("ping %s source %s repeat 6000\n" % (pingdest, pingsource))
        time.sleep(5)
        #self.vrs[0]['vr_sess'].flush()
        #self.vrs[0]['vr_sess'].execute("\n")
        self.o1 = self.vrs[0]['vr_sess'].execute("enable\n")
        self.step.genInfo(self.o1)
        self.o2 = self.vrs[0]['vr_sess'].execute("enable\n")
        self.step.genInfo(self.o1)
        self.out1 = self.vrs[0]['vr_sess'].execute("ping %s source %s repeat 900000000\n" % (pingdest, pingsource))
        #self.step.genInfo(self.out1)
        self.step.genInfo("ping %s source %s repeat 600000\n" % (pingdest, pingsource))
        self.out1 = self.vrs[0]['vr_sess'].execute("ping %s source %s repeat 900000000\n" % (pingdest, pingsource))
        #self.step.genInfo(self.out1)
        #self.out1 = self.vrs[0]['vr_sess'].execute("ping %s source %s repeat 900000000\n" % (pingdest, pingsource))
        #self.step.genInfo(self.out1)
        self.vrs[0]['vr_sess'].close()
        #time.sleep()


    def ping_in_fiber_ArubaLan_L3Switch(self, pingsource, pingdest):
        self.vr_names = self.lan_switch4
        if len(self.vr_names) > 0:
            self.vrs = createSpecificVRInfo(self.vr_names)  
                    
        self.step.genInfo("ping %s source %s repetitions 1000\n" % (pingdest, pingsource))
        time.sleep(5)
        self.out1 = self.vrs[0]['vr_sess'].execute("ping %s source %s repetitions 1000\n" % (pingdest, pingsource))
        #self.step.genInfo(self.out1)
        #self.step.genInfo("ping %s source %s repetitions 10000\n" % (pingdest, pingsource))
        #self.out1 = self.vrs[0]['vr_sess'].execute("ping %s source %s repetitions 10000\n" % (pingdest, pingsource))
        #self.step.genInfo(self.out1)
        #self.out1 = self.vrs[0]['vr_sess'].execute("ping %s source %s repeat 900000000\n" % (pingdest, pingsource))
        #self.step.genInfo(self.out1)
        self.vrs[0]['vr_sess'].close()


    def ping_in_fiber_ArubaWan_L3Switch(self, pingsource, pingdest):
        self.vr_names = self.wan_switch4
        if len(self.vr_names) > 0:
            self.vrs = createSpecificVRInfo(self.vr_names)  
                    
        self.step.genInfo("ping %s source %s repetitions 1000\n" % (pingdest, pingsource))
        time.sleep(5)
        self.out1 = self.vrs[0]['vr_sess'].execute("ping %s source %s repetitions 1000\n" % (pingdest, pingsource))
        #self.step.genInfo(self.out1)
        #self.step.genInfo("ping %s source %s repetitions 10000\n" % (pingdest, pingsource))
        #self.out1 = self.vrs[0]['vr_sess'].execute("ping %s source %s repetitions 10000\n" % (pingdest, pingsource))
        #self.step.genInfo(self.out1)
        #self.out1 = self.vrs[0]['vr_sess'].execute("ping %s source %s repetitions 10000\n" % (pingdest, pingsource))
        #self.step.genInfo(self.out1)
        self.vrs[0]['vr_sess'].close()

    

    def ping_in_L3Switch(self, L3switch, pingsource, pingdest):
                                
        if L3switch == self.wan_switch2:
            self.vr_names = self.wan_switch2
            if len(self.vr_names) > 0:
                self.vrs = createSpecificVRInfo(self.vr_names)   
            
        elif L3switch == self.lan_switch2:
            self.vr_names = self.lan_switch2
            if len(self.vr_names) > 0:
                self.vrs = createSpecificVRInfo(self.vr_names) 
                
        elif L3switch == self.wan_switch3:
            self.vr_names = self.wan_switch3
            if len(self.vr_names) > 0:
                self.vrs = createSpecificVRInfo(self.vr_names)   
                
        elif L3switch == self.lan_switch3:
            self.vr_names = self.lan_switch3
            if len(self.vr_names) > 0:
                self.vrs = createSpecificVRInfo(self.vr_names)   
        else:
            pass
 
        self.step.genInfo("ping %s source %s repeat 999999999\n" % (pingdest, pingsource))
        self.out1 = self.vrs[0]['vr_sess'].execute("ping %s source %s repeat 999999999\n" % (pingdest, pingsource))
        self.step.genInfo("ping %s source %s repeat 600000\n" % (pingdest, pingsource))
        self.out1 = self.vrs[0]['vr_sess'].execute("ping %s source %s repeat 999999999\n" % (pingdest, pingsource))
        self.vrs[0]['vr_sess'].close()
        time.sleep(15)
        


    def config_static_route_nexus(self, dest, nxthop):
        self.vr_names = self.wan_switch1
        if len(self.vr_names) > 0:
            self.vrs = createSpecificVRInfo(self.vr_names)   
        time.sleep(10)                
        self.vrs[0]['vr_sess'].flush()
        self.vrs[0]['vr_sess'].execute("config t\n")   
        self.step.genInfo(((" ip route %s 255.255.255.0 %s\n")) % (dest, nxthop))
        self.vrs[0]['vr_sess'].execute((("ip route %s 255.255.255.0 %s\n")) % (dest, nxthop))  
        self.vrs[0]['vr_sess'].execute((("ip route %s 255.255.255.0 %s\n")) % (dest, nxthop)) 
        self.vrs[0]['vr_sess'].close()
        
        
    def config_static_route_arista(self, dest, nxthop):
        self.vr_names = self.lan_switch1
        if len(self.vr_names) > 0:
            self.vrs = createSpecificVRInfo_1(self.vr_names)   
        time.sleep(10)                
        self.vrs[0]['vr_sess'].flush()
        self.vrs[0]['vr_sess'].execute("enable\n")
        self.vrs[0]['vr_sess'].execute("config t\n")   
        self.step.genInfo(((" ip route %s 255.255.255.0 %s\n")) % (dest, nxthop))
        self.vrs[0]['vr_sess'].execute((("ip route %s 255.255.255.0 %s\n")) % (dest, nxthop))  
        self.vrs[0]['vr_sess'].execute((("ip route %s 255.255.255.0 %s\n")) % (dest, nxthop)) 
        self.vrs[0]['vr_sess'].close()
        
    def config_static_route_cisco3850P(self, dest, nxthop):
        self.vr_names = self.wan_switch2
        if len(self.vr_names) > 0:
            self.vrs = createSpecificVRInfo(self.vr_names)   
        time.sleep(10)                
        self.vrs[0]['vr_sess'].flush()
        self.vrs[0]['vr_sess'].execute("config t\n")   
        self.step.genInfo(" ip route %s %s\n" % (dest, nxthop))
        self.vrs[0]['vr_sess'].execute((("ip route %s 255.255.255.0 %s\n")) % (dest, nxthop))  
        self.vrs[0]['vr_sess'].execute((("ip route %s 255.255.255.0 %s\n")) % (dest, nxthop)) 
        self.vrs[0]['vr_sess'].close()

    def config_static_route_cisco3850N(self, dest, nxthop):
        self.vr_names = self.lan_switch2
        if len(self.vr_names) > 0:
            self.vrs = createSpecificVRInfo(self.vr_names)   
        time.sleep(10)                
        self.vrs[0]['vr_sess'].flush()
        self.vrs[0]['vr_sess'].execute("config t\n")   
        self.step.genInfo(((" ip route %s 255.255.255.0 %s\n")) % (dest, nxthop))
        self.vrs[0]['vr_sess'].execute((("ip route %s 255.255.255.0 %s\n")) % (dest, nxthop))  
        self.vrs[0]['vr_sess'].execute((("ip route %s 255.255.255.0 %s\n")) % (dest, nxthop)) 
        self.vrs[0]['vr_sess'].close()        

    def config_static_route_cisco3850_4(self, dest, nxthop):
        self.vr_names = self.wan_switch3
        if len(self.vr_names) > 0:
            self.vrs = createSpecificVRInfo(self.vr_names)   
        time.sleep(10)                
        self.vrs[0]['vr_sess'].flush()
        self.vrs[0]['vr_sess'].execute("config t\n")   
        self.step.genInfo(((" ip route %s 255.255.255.0 %s\n")) % (dest, nxthop))
        self.vrs[0]['vr_sess'].execute((("ip route %s 255.255.255.0 %s\n")) % (dest, nxthop))  
        self.vrs[0]['vr_sess'].execute("ip route %s %s\n" % (dest, nxthop)) 
        self.vrs[0]['vr_sess'].close()        



    def config_static_route_cisco3850_5(self, dest, nxthop):
        self.vr_names = self.lan_switch3
        if len(self.vr_names) > 0:
            self.vrs = createSpecificVRInfo(self.vr_names)   
        time.sleep(10)                
        self.vrs[0]['vr_sess'].flush()
        self.vrs[0]['vr_sess'].execute("config t\n")   
        self.step.genInfo(((" ip route %s 255.255.255.0 %s\n")) % (dest, nxthop))
        self.vrs[0]['vr_sess'].execute((("ip route %s 255.255.255.0 %s\n")) % (dest, nxthop))  
        self.vrs[0]['vr_sess'].execute((("ip route %s 255.255.255.0 %s\n")) % (dest, nxthop)) 
        self.vrs[0]['vr_sess'].close()          


    def clean_static_route_at_arista_L3switch(self, switchname):
        self.appliance_ip_all = []
        self.applinace_nexthop_all = []
        for key in list(self.rtrDic1.keys()):
            self.appliance_ip_all.append(self.rtrDic1[key][0])
            self.applinace_nexthop_all.append(self.rtrDic1[key][1])
        
        self.step.genInfo(" appliance_ip_all = %s" % self.appliance_ip_all)
        self.step.genInfo(" applinace_nexthop_all = %s" % self.applinace_nexthop_all)
        
        self.appliance_ip_all_long = len(self.appliance_ip_all)
        self.applinace_nexthop_all_long = len(self.applinace_nexthop_all)
        
        self.vr_names = switchname
        if len(self.vr_names) > 0:
            self.vrs = createSpecificVRInfo_1(self.vr_names)   
        time.sleep(10)                
        self.vrs[0]['vr_sess'].flush()
        self.vrs[0]['vr_sess'].execute("config t\n")   
        
        
        for a in self.appliance_ip_all:
            self.m1 = re.search('\d+\.\d+\.\d+', a)
            if self.m1 != None:
                self.get3partA = self.m1.group()
                self.get3partA_1 = self.get3partA+'.0'
                self.get3partB = self.get3partA+'.0'+'/24'
                for b in range(0,self.appliance_ip_all_long):
                    self.step.genInfo("no ip route %s %s\n" % (self.get3partB, self.appliance_ip_all[b]))
                    self.vrs[0]['vr_sess'].execute("no ip route %s %s\n" % (self.get3partB, self.appliance_ip_all[b]))
                    self.vrs[0]['vr_sess'].execute("no ip route %s %s\n" % (self.get3partB, self.appliance_ip_all[b]))
                    self.vrs[0]['vr_sess'].execute((("no ip route %s 255.255.255.0 %s\n")) % (self.get3partA_1, self.appliance_ip_all[b]))                    
                    self.vrs[0]['vr_sess'].execute((("no ip route %s 255.255.255.0 %s\n")) % (self.get3partA_1, self.appliance_ip_all[b]))
                    
                    self.step.genInfo((("no ip route %s 255.255.255.0 %s\n")) % (self.vlan_ipwith_0, self.appliance_ip_all[b])) 
                    self.vrs[0]['vr_sess'].execute((("no ip route %s 255.255.255.0 %s\n")) % (self.vlan_ipwith_0, self.appliance_ip_all[b]))            
                    self.vrs[0]['vr_sess'].execute((("no ip route %s 255.255.255.0 %s\n")) % (self.vlan_ipwith_0, self.appliance_ip_all[b])) 
                    
                    self.step.genInfo((("no ip route %s 255.255.255.0 %s\n")) % (self.vlan_ipwith_0, self.app_vlan_ip))
                    self.vrs[0]['vr_sess'].execute((("no ip route %s 255.255.255.0 %s\n")) % (self.vlan_ipwith_0, self.app_vlan_ip))            
                    self.vrs[0]['vr_sess'].execute((("no ip route %s 255.255.255.0 %s\n")) % (self.vlan_ipwith_0, self.app_vlan_ip))
                    
        self.vrs[0]['vr_sess'].close()              





    def clean_static_route_at_L3switch(self, switchname):
        self.appliance_ip_all = []
        self.applinace_nexthop_all = []
        for key in list(self.rtrDic1.keys()):
            self.appliance_ip_all.append(self.rtrDic1[key][0])
            self.applinace_nexthop_all.append(self.rtrDic1[key][1])
        
        self.step.genInfo(" appliance_ip_all = %s" % self.appliance_ip_all)
        self.step.genInfo(" applinace_nexthop_all = %s" % self.applinace_nexthop_all)
        
        self.appliance_ip_all_long = len(self.appliance_ip_all)
        self.applinace_nexthop_all_long = len(self.applinace_nexthop_all)
        
        self.vr_names = switchname
        if len(self.vr_names) > 0:
            self.vrs = createSpecificVRInfo(self.vr_names)   
        time.sleep(10)                
        self.vrs[0]['vr_sess'].flush()
        self.vrs[0]['vr_sess'].execute("config t\n")   
        
        
        for a in self.appliance_ip_all:
            self.m1 = re.search('\d+\.\d+\.\d+', a)
            if self.m1 != None:
                self.get3partA = self.m1.group()
                self.get3partA_1 = self.get3partA+'.0'
                self.get3partB = self.get3partA+'.0'+'/24'
                for b in range(0,self.appliance_ip_all_long):
                    self.step.genInfo("no ip route %s %s\n" % (self.get3partB, self.appliance_ip_all[b]))
                    self.vrs[0]['vr_sess'].execute("no ip route %s %s\n" % (self.get3partB, self.appliance_ip_all[b])) 
                    self.vrs[0]['vr_sess'].execute("no ip route %s %s\n" % (self.get3partB, self.appliance_ip_all[b]))
                    time.sleep(3)
                    
                    self.step.genInfo((("no ip route %s 255.255.255.0 %s\n")) % (self.get3partA_1, self.appliance_ip_all[b]))
                    self.vrs[0]['vr_sess'].execute((("no ip route %s 255.255.255.0 %s\n")) % (self.get3partA_1, self.appliance_ip_all[b])) 
                    self.vrs[0]['vr_sess'].execute((("no ip route %s 255.255.255.0 %s\n")) % (self.get3partA_1, self.appliance_ip_all[b]))
                    time.sleep(3)
                    
                    self.step.genInfo((("no ip route %s 255.255.255.0 %s\n")) % (self.get3partA_1, self.app_vlan_ip))
                    self.vrs[0]['vr_sess'].execute((("no ip route %s 255.255.255.0 %s\n")) % (self.get3partA_1, self.app_vlan_ip)) 
                    self.vrs[0]['vr_sess'].execute((("no ip route %s 255.255.255.0 %s\n")) % (self.get3partA_1, self.app_vlan_ip))
                    time.sleep(3)
                    
                    self.step.genInfo((("no ip route %s 255.255.255.0 %s\n")) % (self.Atg1_interface[2], self.appliance_ip_all[b]))
                    self.vrs[0]['vr_sess'].execute((("no ip route %s 255.255.255.0 %s\n")) % (self.Atg1_interface[2], self.appliance_ip_all[b]))                    
                    self.vrs[0]['vr_sess'].execute((("no ip route %s 255.255.255.0 %s\n")) % (self.Atg1_interface[2], self.appliance_ip_all[b]))
                    time.sleep(3)
                    
                    self.step.genInfo((("no ip route %s 255.255.255.0 %s\n")) % (self.vlan_ipwith_0, self.appliance_ip_all[b])) 
                    self.vrs[0]['vr_sess'].execute((("no ip route %s 255.255.255.0 %s\n")) % (self.vlan_ipwith_0, self.appliance_ip_all[b]))            
                    self.vrs[0]['vr_sess'].execute((("no ip route %s 255.255.255.0 %s\n")) % (self.vlan_ipwith_0, self.appliance_ip_all[b]))
                    time.sleep(3)
                    
                    self.step.genInfo((("no ip route %s 255.255.255.0 %s\n")) % (self.vlan_ipwith_0, self.app_vlan_ip))
                    self.vrs[0]['vr_sess'].execute((("no ip route %s 255.255.255.0 %s\n")) % (self.vlan_ipwith_0, self.app_vlan_ip))            
                    self.vrs[0]['vr_sess'].execute((("no ip route %s 255.255.255.0 %s\n")) % (self.vlan_ipwith_0, self.app_vlan_ip))
                    time.sleep(3)
                    
                    self.step.genInfo((("no ip route %s 255.255.255.0 %s\n")) % (self.vlan_ipwith_0, self.app_vlan_ip))
                    self.vrs[0]['vr_sess'].execute((("no ip route %s 255.255.255.0 %s\n")) % (self.vlan_ipwith_0, self.app_vlan_ip))            
                    self.vrs[0]['vr_sess'].execute((("no ip route %s 255.255.255.0 %s\n")) % (self.vlan_ipwith_0, self.app_vlan_ip))
                    time.sleep(3)
                    
                    self.step.genInfo((("no ip route %s 255.255.255.0 %s\n")) % (self.Atg1_interface[2], self.app_vlan_ip))
                    self.vrs[0]['vr_sess'].execute((("no ip route %s 255.255.255.0 %s\n")) % (self.Atg1_interface[2], self.app_vlan_ip))            
                    self.vrs[0]['vr_sess'].execute((("no ip route %s 255.255.255.0 %s\n")) % (self.Atg1_interface[2], self.app_vlan_ip))
                    
        self.vrs[0]['vr_sess'].close()              


    def cisco3850P_delete_static_route(self, dest, nxthop):
        self.vr_names = self.wan_switch2
        if len(self.vr_names) > 0:
            self.vrs = createSpecificVRInfo(self.vr_names)   
        time.sleep(10)                
        self.vrs[0]['vr_sess'].flush()
        self.vrs[0]['vr_sess'].execute("config t\n")   
        self.step.genInfo(" ip route %s %s\n" % (dest, nxthop))
        self.vrs[0]['vr_sess'].execute("no ip route %s %s\n" % (dest, nxthop))  
        self.vrs[0]['vr_sess'].execute("no ip route %s %s\n" % (dest, nxthop)) 
        self.vrs[0]['vr_sess'].close() 


    def cisco3850N_delete_static_route(self, dest, nxthop):
        self.vr_names = self.lan_switch2
        if len(self.vr_names) > 0:
            self.vrs = createSpecificVRInfo(self.vr_names)   
        time.sleep(10)                
        self.vrs[0]['vr_sess'].flush()
        self.vrs[0]['vr_sess'].execute("config t\n")   
        self.step.genInfo(((" no ip route %s 255.255.255.0 %s\n")) % (dest, nxthop))
        self.vrs[0]['vr_sess'].execute((("no ip route %s 255.255.255.0 %s\n")) % (dest, nxthop))  
        self.vrs[0]['vr_sess'].execute((("no ip route %s 255.255.255.0 %s\n")) % (dest, nxthop)) 
        self.vrs[0]['vr_sess'].close() 


    def cisco3850_4_delete_static_route(self, dest, nxthop):
        self.vr_names = self.wan_switch3
        if len(self.vr_names) > 0:
            self.vrs = createSpecificVRInfo(self.vr_names)   
        time.sleep(10)                
        self.vrs[0]['vr_sess'].flush()
        self.vrs[0]['vr_sess'].execute("config t\n")   
        self.step.genInfo(((" no ip route %s 255.255.255.0 %s\n")) % (dest, nxthop))
        self.vrs[0]['vr_sess'].execute((("no ip route %s 255.255.255.0 %s\n")) % (dest, nxthop))  
        self.vrs[0]['vr_sess'].execute((("no ip route %s 255.255.255.0 %s\n")) % (dest, nxthop)) 
        self.vrs[0]['vr_sess'].close()              


    def cisco3850_5_delete_static_route(self, dest, nxthop):
        self.vr_names = self.lan_switch3
        if len(self.vr_names) > 0:
            self.vrs = createSpecificVRInfo(self.vr_names)   
        time.sleep(10)                
        self.vrs[0]['vr_sess'].flush()
        self.vrs[0]['vr_sess'].execute("config t\n")   
        self.step.genInfo(((" no ip route %s 255.255.255.0 %s\n")) % (dest, nxthop))
        self.vrs[0]['vr_sess'].execute((("no ip route %s 255.255.255.0 %s\n")) % (dest, nxthop))  
        self.vrs[0]['vr_sess'].execute((("no ip route %s 255.255.255.0 %s\n")) % (dest, nxthop)) 
        self.vrs[0]['vr_sess'].close()                  




    def compare_after_change_speed(self, interf): 
        for b in range(18):
            time.sleep(10)        
            self.cliout = self.show_interface_admin_link(interf)
            if self.cliout[1] == "yes":
                break
        
        if self.cliout[0] == "yes" and self.cliout[1] == "yes":
            self.step.genInfo(" After change speed, admin, link both up. ")
        else:
            raise AssertionError(" Either link or admin down, after change speed. ")
 
        self.cliInterface = self.cli_show_interface(interf)
        self.step.genInfo(" ======== after change speed following cli show interface ======== ")
        self.step.genInfo(json.dumps(self.cliInterface,indent=4))
             
        self.gms_out1 = self.getApplianceInterfaceUI(interf)
        self.step.genInfo(" ======== after change speed following WEBUI show interface ======== ")
        self.step.genInfo(json.dumps(self.gms_out1,indent=4))    
                    
        self.m1 = re.search('%s' % self.cliInterface["Speed"], self.gms_out1["speed"])
        self.m2 = re.search('%s' % self.cliInterface["Duplex"], self.gms_out1["duplex"])        
                    
        if self.m1 != None or (self.cliInterface["Speed"] == self.gms_out1["speed"]):  
            self.step.genInfo(" After change speed, cli speed, same as webui speed . ")
        else:
            raise AssertionError(" After change speed, cli and webui, speed not same. ")  
        
        if self.m2 != None or (self.cliInterface["Duplex"] == self.gms_out1["duplex"]):
            self.step.genInfo(" After change speed, cli duplex same as webui duplex. ")
        else:
            raise AssertionError(" After change speed, cli and webui, duplex not same. ")  


    def nexus_change_speed(self, x, speed):
        self.vr_names = self.wan_switch1
        if len(self.vr_names) > 0:
            self.vrs = createSpecificVRInfo(self.vr_names)

        for key in list(self.switch1_twan_appliance.keys()):
            if key == x:
                self.switch1_interf = self.switch1_twan_appliance[key]
        self.step.genStep(" Following Appliance and Switch1 to change speed. ")
        self.step.genInfo(" Appliance interface = %s " % x)
        self.step.genInfo(" Switch1 interface = %s " % self.switch1_interf)

        time.sleep(5)
        self.vrs[0]['vr_sess'].flush()
        self.vrs[0]['vr_sess'].execute("enable\n")        
        self.vrs[0]['vr_sess'].execute("config t\n")
        self.step.genInfo("interface %s\n" % self.switch1_interf)
        self.vrs[0]['vr_sess'].execute("interface %s\n" % self.switch1_interf)
        self.step.genInfo("speed %s\n" % speed)
        self.vrs[0]['vr_sess'].execute("speed %s\n" % speed)
        #self.vrs[0]['vr_sess'].execute("%s\n" % originallow)
        self.vrs[0]['vr_sess'].close() 



    def arista_change_speed(self, x, speed):
        self.vr_names = self.lan_switch1
        if len(self.vr_names) > 0:
            self.vrs = createSpecificVRInfo_1(self.vr_names)

        for key in list(self.switch2_tlan_appliance.keys()):
            if key == x:
                self.switch1_interf = self.switch2_tlan_appliance[key]
        self.step.genStep(" Following Appliance and Switch1 to change speed. ")
        self.step.genInfo(" Appliance interface = %s " % x)
        self.step.genInfo(" Switch1 interface = %s " % self.switch1_interf)

        time.sleep(5)
        self.vrs[0]['vr_sess'].flush()
        self.vrs[0]['vr_sess'].execute("enable\n")        
        self.vrs[0]['vr_sess'].execute("config t\n")
        self.step.genInfo("interface %s\n" % self.switch1_interf)
        self.vrs[0]['vr_sess'].execute("interface %s\n" % self.switch1_interf)
        self.step.genInfo("speed %s\n" % speed)
        self.vrs[0]['vr_sess'].execute("speed %s\n" % speed)
        #self.vrs[0]['vr_sess'].execute("%s\n" % originallow)
        self.vrs[0]['vr_sess'].close() 



    def cisco3850_P_change_speed(self, x, speed):
        self.vr_names = self.wan_switch2
        if len(self.vr_names) > 0:
            self.vrs = createSpecificVRInfo(self.vr_names)

        for key in list(self.switch3_wan_appliance.keys()):
            if key == x:
                self.switch1_interf = self.switch3_wan_appliance[key]
        self.step.genStep(" Following Appliance and Switch1 to change speed. ")
        self.step.genInfo(" Appliance interface = %s " % x)
        self.step.genInfo(" Switch1 interface = %s " % self.switch1_interf)

        time.sleep(5)
        self.vrs[0]['vr_sess'].flush()        
        self.vrs[0]['vr_sess'].execute("config t\n")
        self.step.genInfo("interface %s\n" % self.switch1_interf)
        self.vrs[0]['vr_sess'].execute("interface %s\n" % self.switch1_interf)
        self.step.genInfo("speed %s\n" % speed)
        self.vrs[0]['vr_sess'].execute("speed %s\n" % speed)
        #self.vrs[0]['vr_sess'].execute("%s\n" % originallow)
        self.vrs[0]['vr_sess'].close() 




    def cisco3850_N_change_speed(self, x, speed):
        self.vr_names = self.lan_switch2
        if len(self.vr_names) > 0:
            self.vrs = createSpecificVRInfo(self.vr_names)

        for key in list(self.switch4_lan_appliance.keys()):
            if key == x:
                self.switch1_interf = self.switch4_lan_appliance[key]
        self.step.genStep(" Following Appliance and Switch1 to change speed. ")
        self.step.genInfo(" Appliance interface = %s " % x)
        self.step.genInfo(" Switch1 interface = %s " % self.switch1_interf)

        time.sleep(5)
        self.vrs[0]['vr_sess'].flush()        
        self.vrs[0]['vr_sess'].execute("config t\n")
        self.step.genInfo("interface %s\n" % self.switch1_interf)
        self.vrs[0]['vr_sess'].execute("interface %s\n" % self.switch1_interf)
        self.step.genInfo("speed %s\n" % speed)
        self.vrs[0]['vr_sess'].execute("speed %s\n" % speed)
        #self.vrs[0]['vr_sess'].execute("%s\n" % originallow)
        self.vrs[0]['vr_sess'].close() 



    def cisco3850_5_change_speed(self, x, speed):
        self.vr_names = self.lan_switch3
        if len(self.vr_names) > 0:
            self.vrs = createSpecificVRInfo(self.vr_names)

        for key in list(self.switch6_lan_appliance.keys()):
            if key == x:
                self.switch1_interf = self.switch6_lan_appliance[key]
        self.step.genStep(" Following Appliance and Switch1 to change speed. ")
        self.step.genInfo(" Appliance interface = %s " % x)
        self.step.genInfo(" Switch1 interface = %s " % self.switch1_interf)

        time.sleep(5)
        self.vrs[0]['vr_sess'].flush()        
        self.vrs[0]['vr_sess'].execute("config t\n")
        self.step.genInfo("interface %s\n" % self.switch1_interf)
        self.vrs[0]['vr_sess'].execute("interface %s\n" % self.switch1_interf)
        self.step.genInfo("speed %s\n" % speed)
        self.vrs[0]['vr_sess'].execute("speed %s\n" % speed)
        #self.vrs[0]['vr_sess'].execute("%s\n" % originallow)
        self.vrs[0]['vr_sess'].close() 




    def cisco3850_4_change_speed(self, x, speed):
        self.vr_names = self.wan_switch3
        if len(self.vr_names) > 0:
            self.vrs = createSpecificVRInfo(self.vr_names)

        for key in list(self.switch5_wan_appliance.keys()):
            if key == x:
                self.switch1_interf = self.switch5_wan_appliance[key]
        self.step.genStep(" Following Appliance and Switch1 to change speed. ")
        self.step.genInfo(" Appliance interface = %s " % x)
        self.step.genInfo(" Switch1 interface = %s " % self.switch1_interf)

        time.sleep(5)
        self.vrs[0]['vr_sess'].flush()        
        self.vrs[0]['vr_sess'].execute("config t\n")
        self.step.genInfo("interface %s\n" % self.switch1_interf)
        self.vrs[0]['vr_sess'].execute("interface %s\n" % self.switch1_interf)
        self.step.genInfo("speed %s\n" % speed)
        self.vrs[0]['vr_sess'].execute("speed %s\n" % speed)
        #self.vrs[0]['vr_sess'].execute("%s\n" % originallow)
        self.vrs[0]['vr_sess'].close() 


    def cisco3850_4_wan_ADD_vlan2200_in_portConfig(self, x):
        self.vr_names = self.wan_switch3
        if len(self.vr_names) > 0:
            self.vrs = createSpecificVRInfo(self.vr_names)

        for key in list(self.switch5_wan_appliance.keys()):
            if key == x:
                self.switch1_interf = self.switch5_wan_appliance[key]
        self.step.genStep(" Following Appliance and Switch1 to change speed. ")
        self.step.genInfo(" Appliance interface = %s " % x)
        self.step.genInfo(" Switch1 interface = %s " % self.switch1_interf)
            
        self.vrs[0]['vr_sess'].flush()
        for y1 in range(5):
            self.vrs[0]['vr_sess'].flush()
            self.step.genInfo(" loop y1 = %s" % y1)
            self.step.genInfo(" switch1_interf = %s" % self.switch1_interf)
            #self.wanvrs_0['vr_sess'].flush()
            self.switchInfo = self.vrs[0]['vr_sess'].execute("sh run interface %s\n" % self.switch1_interf)
            self.step.genInfo(self.switchInfo)
            self.switchInfo = self.switchInfo.split('\n')
            self.step.genInfo(" ========================== ")
            self.step.genInfo(self.switchInfo)
            self.step.genInfo(" ========================== ")
            if len(self.switchInfo) > 9:
                break           
                                            
        self.switchInfo2 = [b1.strip('\r') for b1 in self.switchInfo]
        self.step.genInfo(list(self.switchInfo2))
        self.step.genInfo(" ========================== ")
        
        self.step.genInfo(" switch1_interf = %s" % self.switch1_interf)        
        m1 = re.search('g', self.switch1_interf)
        if m1 != None:
            self.getSlotPort = self.switch1_interf.strip('g')
            self.step.genInfo(" getSlotPort = %s" % self.getSlotPort)
            self.find = "interface GigabitEthernet"+self.getSlotPort
            self.step.genInfo(" find = %s" % self.find)
            for y2 in self.switchInfo2:
                if y2 == self.find:
                    self.index = self.switchInfo2.index(y2)
        self.switchOut1 = self.switchInfo2[self.index::]
        self.step.genInfo(self.switchOut1)
        for y3 in self.switchOut1:
            self.m1 = re.search('trunk allowed vlan', y3)
            if self.m1 != None:
                self.allowed = y3
        self.step.genInfo(" ======================= ")
        self.step.genInfo("origin allowed = %s" % self.allowed)
        self.vrs[0]['vr_sess'].close()
        
        self.newLine = self.allowed+','+self.vlan_number
        
        if len(self.vr_names) > 0:
            self.vrs = createSpecificVRInfo(self.vr_names)
        self.vrs[0]['vr_sess'].flush()
        #self.vrs[0]['vr_sess'].execute("enable\n")
        self.vrs[0]['vr_sess'].execute("config t\n")
        self.step.genInfo("interface %s \n" % self.switch1_interf)
        self.vrs[0]['vr_sess'].execute("interface %s \n" % self.switch1_interf)
        self.step.genInfo("%s\n" % self.newLine)
        self.vrs[0]['vr_sess'].execute("%s\n" % self.newLine)
        time.sleep(5)
        self.vrs[0]['vr_sess'].execute("%s\n" % self.newLine)
        self.vrs[0]['vr_sess'].close()       
        
        return self.allowed



    def cisco3850_4_wan_DELETE_vlan2200_in_portConfig(self, x, originallow):
        self.vr_names = self.wan_switch3
        if len(self.vr_names) > 0:
            self.vrs = createSpecificVRInfo(self.vr_names)

        for key in list(self.switch5_wan_appliance.keys()):
            if key == x:
                self.switch1_interf = self.switch5_wan_appliance[key]
        self.step.genStep(" Following Appliance and Switch1 to change speed. ")
        self.step.genInfo(" Appliance interface = %s " % x)
        self.step.genInfo(" Switch1 interface = %s " % self.switch1_interf)    
    
        time.sleep(5)
        self.vrs[0]['vr_sess'].flush()        
        self.vrs[0]['vr_sess'].execute("config t\n")
        self.step.genInfo("interface %s\n" % self.switch1_interf)
        self.vrs[0]['vr_sess'].execute("interface %s\n" % self.switch1_interf)
        self.step.genInfo("%s\n" % originallow)
        self.vrs[0]['vr_sess'].execute("%s\n" % originallow)
        self.vrs[0]['vr_sess'].execute("%s\n" % originallow)
        self.vrs[0]['vr_sess'].close() 



    def cisco3850_5_lan_ADD_vlan2200_in_portConfig(self, x):
        self.vr_names = self.lan_switch3
        if len(self.vr_names) > 0:
            self.vrs = createSpecificVRInfo(self.vr_names)

        for key in list(self.switch6_lan_appliance.keys()):
            if key == x:
                self.switch1_interf = self.switch6_lan_appliance[key]
        self.step.genStep(" Following Appliance and Switch1 to change speed. ")
        self.step.genInfo(" Appliance interface = %s " % x)
        self.step.genInfo(" Switch1 interface = %s " % self.switch1_interf)
            
        self.vrs[0]['vr_sess'].flush()
        for y1 in range(5):
            self.vrs[0]['vr_sess'].flush()
            self.step.genInfo(" loop y1 = %s" % y1)
            self.step.genInfo(" switch1_interf = %s" % self.switch1_interf)
            #self.wanvrs_0['vr_sess'].flush()
            self.switchInfo = self.vrs[0]['vr_sess'].execute("sh run interface %s\n" % self.switch1_interf)
            self.step.genInfo(self.switchInfo)
            self.switchInfo = self.switchInfo.split('\n')
            self.step.genInfo(" ========================== ")
            self.step.genInfo(self.switchInfo)
            self.step.genInfo(" ========================== ")
            if len(self.switchInfo) > 9:
                break           
                                            
        self.switchInfo2 = [b1.strip('\r') for b1 in self.switchInfo]
        self.step.genInfo(list(self.switchInfo2))
        self.step.genInfo(" ========================== ")
        
        self.step.genInfo(" switch1_interf = %s" % self.switch1_interf)        
        m1 = re.search('g', self.switch1_interf)
        if m1 != None:
            self.getSlotPort = self.switch1_interf.strip('g')
            self.step.genInfo(" getSlotPort = %s" % self.getSlotPort)
            self.find = "interface GigabitEthernet"+self.getSlotPort
            self.step.genInfo(" find = %s" % self.find)
            for y2 in self.switchInfo2:
                if y2 == self.find:
                    self.index = self.switchInfo2.index(y2)
        self.switchOut1 = self.switchInfo2[self.index::]
        self.step.genInfo(self.switchOut1)
        for y3 in self.switchOut1:
            self.m1 = re.search('trunk allowed vlan', y3)
            if self.m1 != None:
                self.allowed = y3
        self.step.genInfo(" ======================= ")
        self.step.genInfo("origin allowed = %s" % self.allowed)
        self.vrs[0]['vr_sess'].close()
        
        self.newLine = self.allowed+','+self.vlan_number
        
        if len(self.vr_names) > 0:
            self.vrs = createSpecificVRInfo(self.vr_names)
        self.vrs[0]['vr_sess'].flush()
        #self.vrs[0]['vr_sess'].execute("enable\n")
        self.vrs[0]['vr_sess'].execute("config t\n")
        self.step.genInfo("interface %s \n" % self.switch1_interf)
        self.vrs[0]['vr_sess'].execute("interface %s \n" % self.switch1_interf)
        self.step.genInfo("%s\n" % self.newLine)
        self.vrs[0]['vr_sess'].execute("%s\n" % self.newLine)
        time.sleep(5)
        self.vrs[0]['vr_sess'].execute("%s\n" % self.newLine)
        self.vrs[0]['vr_sess'].close()       
        
        return self.allowed
        

    def cisco3850_5_lan_DELETE_vlan2200_in_portConfig(self, x, originallow):
        self.vr_names = self.lan_switch3
        if len(self.vr_names) > 0:
            self.vrs = createSpecificVRInfo(self.vr_names)

        for key in list(self.switch6_lan_appliance.keys()):
            if key == x:
                self.switch1_interf = self.switch6_lan_appliance[key]
        self.step.genStep(" Following Appliance and Switch1 to change speed. ")
        self.step.genInfo(" Appliance interface = %s " % x)
        self.step.genInfo(" Switch1 interface = %s " % self.switch1_interf)    
    
        time.sleep(5)
        self.vrs[0]['vr_sess'].flush()        
        self.vrs[0]['vr_sess'].execute("config t\n")
        self.step.genInfo("interface %s\n" % self.switch1_interf)
        self.vrs[0]['vr_sess'].execute("interface %s\n" % self.switch1_interf)
        self.step.genInfo("%s\n" % originallow)
        self.vrs[0]['vr_sess'].execute("%s\n" % originallow)
        self.vrs[0]['vr_sess'].execute("%s\n" % originallow)
        self.vrs[0]['vr_sess'].close() 



    def cisco3850N_lan_ADD_vlan2200_in_portConfig(self, x):
        self.vr_names = self.lan_switch2
        if len(self.vr_names) > 0:
            self.vrs = createSpecificVRInfo_1(self.vr_names)

        for key in list(self.switch4_lan_appliance.keys()):
            if key == x:
                self.switch1_interf = self.switch4_lan_appliance[key]
        self.step.genStep(" Following Appliance and Switch1 to change speed. ")
        self.step.genInfo(" Appliance interface = %s " % x)
        self.step.genInfo(" Switch1 interface = %s " % self.switch1_interf)
            
        self.vrs[0]['vr_sess'].flush()
        for y1 in range(5):
            self.vrs[0]['vr_sess'].flush()
            self.step.genInfo(" loop y1 = %s" % y1)
            self.step.genInfo(" switch1_interf = %s" % self.switch1_interf)
            #self.wanvrs_0['vr_sess'].flush()
            self.switchInfo = self.vrs[0]['vr_sess'].execute("sh run interface %s\n" % self.switch1_interf)
            self.step.genInfo(self.switchInfo)
            self.switchInfo = self.switchInfo.split('\n')
            self.step.genInfo(" ========================== ")
            self.step.genInfo(self.switchInfo)
            self.step.genInfo(" ========================== ")
            if len(self.switchInfo) > 9:
                break           
                                            
        self.switchInfo2 = [b1.strip('\r') for b1 in self.switchInfo]
        self.step.genInfo(list(self.switchInfo2))
        self.step.genInfo(" ========================== ")
        
        self.step.genInfo(" switch1_interf = %s" % self.switch1_interf)        
        m1 = re.search('g', self.switch1_interf)
        if m1 != None:
            self.getSlotPort = self.switch1_interf.strip('g')
            self.step.genInfo(" getSlotPort = %s" % self.getSlotPort)
            self.find = "interface GigabitEthernet"+self.getSlotPort
            self.step.genInfo(" find = %s" % self.find)
            for y2 in self.switchInfo2:
                if y2 == self.find:
                    self.index = self.switchInfo2.index(y2)
        self.switchOut1 = self.switchInfo2[self.index::]
        self.step.genInfo(self.switchOut1)
        for y3 in self.switchOut1:
            self.m1 = re.search('trunk allowed vlan', y3)
            if self.m1 != None:
                self.allowed = y3
        self.step.genInfo(" ======================= ")
        self.step.genInfo("origin allowed = %s" % self.allowed)
        self.vrs[0]['vr_sess'].close()
        
        self.newLine = self.allowed+','+self.vlan_number
        
        if len(self.vr_names) > 0:
            self.vrs = createSpecificVRInfo_1(self.vr_names)
        self.vrs[0]['vr_sess'].flush()
        self.vrs[0]['vr_sess'].execute("enable\n")
        self.vrs[0]['vr_sess'].execute("config t\n")
        self.step.genInfo("interface %s \n" % self.switch1_interf)
        self.vrs[0]['vr_sess'].execute("interface %s \n" % self.switch1_interf)
        self.step.genInfo("%s\n" % self.newLine)
        self.vrs[0]['vr_sess'].execute("%s\n" % self.newLine)
        time.sleep(5)
        self.vrs[0]['vr_sess'].execute("%s\n" % self.newLine)
        self.vrs[0]['vr_sess'].close()       
        
        return self.allowed


    def cisco3850N_lan_DELETE_vlan2200_in_portConfig(self, x, originallow):
        self.vr_names = self.lan_switch2
        if len(self.vr_names) > 0:
            self.vrs = createSpecificVRInfo_1(self.vr_names)

        for key in list(self.switch4_lan_appliance.keys()):
            if key == x:
                self.switch1_interf = self.switch4_lan_appliance[key]
        self.step.genStep(" Following Appliance and Switch1 to change speed. ")
        self.step.genInfo(" Appliance interface = %s " % x)
        self.step.genInfo(" Switch1 interface = %s " % self.switch1_interf)    
    
        time.sleep(5)
        self.vrs[0]['vr_sess'].flush()        
        self.vrs[0]['vr_sess'].execute("config t\n")
        self.step.genInfo("interface %s\n" % self.switch1_interf)
        self.vrs[0]['vr_sess'].execute("interface %s\n" % self.switch1_interf)
        self.step.genInfo("%s\n" % originallow)
        self.vrs[0]['vr_sess'].execute("%s\n" % originallow)
        self.vrs[0]['vr_sess'].execute("%s\n" % originallow)
        self.vrs[0]['vr_sess'].close() 



    def arista_tlan_ADD_vlan2200_in_portConfig(self, x):
        self.vr_names = self.lan_switch1
        if len(self.vr_names) > 0:
            self.vrs = createSpecificVRInfo_1(self.vr_names)

        for key in list(self.switch2_tlan_appliance.keys()):
            if key == x:
                self.switch1_interf = self.switch2_tlan_appliance[key]
        self.step.genStep(" Following Appliance and Switch1 to change speed. ")
        self.step.genInfo(" Appliance interface = %s " % x)
        self.step.genInfo(" Switch1 interface = %s " % self.switch1_interf)
            
        self.vrs[0]['vr_sess'].flush()
        self.vrs[0]['vr_sess'].execute("enable\n")
               
        for y1 in range(5):
            self.vrs[0]['vr_sess'].flush()
            self.step.genInfo(" loop y1 = %s" % y1)
            self.step.genInfo(" switch1_interf = %s" % self.switch1_interf)
            #self.wanvrs_0['vr_sess'].flush()
            self.switchInfo = self.vrs[0]['vr_sess'].execute("sh run interface %s\n" % self.switch1_interf)
            self.step.genInfo(self.switchInfo)
            self.switchInfo = self.switchInfo.split('\n')
            self.step.genInfo(" ========================== ")
            self.step.genInfo(self.switchInfo)
            self.step.genInfo(" ========================== ")
            if len(self.switchInfo) >= 5:
                break   
                                            
        self.switchInfo2 = [b1.strip('\r') for b1 in self.switchInfo]
        self.step.genInfo(list(self.switchInfo2))
        self.step.genInfo(" ========================== ")
                                       
        m1 = re.search('eth', self.switch1_interf)
        if m1 != None:
            self.getSlotPort = self.switch1_interf.strip('eth')
            self.find = "interface Ethernet"+self.getSlotPort
            for y2 in self.switchInfo2:
                if y2 == self.find:
                    self.index = self.switchInfo2.index(y2)
        self.switchOut1 = self.switchInfo2[self.index::]
        self.step.genInfo(self.switchOut1)
        for y3 in self.switchOut1:
            self.m1 = re.search('trunk allowed vlan', y3)
            if self.m1 != None:
                self.allowed = y3
        self.step.genInfo(" ======================= ")
        self.step.genInfo("origin allowed = %s" % self.allowed)
        self.vrs[0]['vr_sess'].close()
        
        self.newLine = self.allowed+','+self.vlan_number
        
        if len(self.vr_names) > 0:
            self.vrs = createSpecificVRInfo_1(self.vr_names)
        self.vrs[0]['vr_sess'].flush()
        self.vrs[0]['vr_sess'].execute("enable\n")
        self.vrs[0]['vr_sess'].execute("config t\n")
        self.step.genInfo("interface %s \n" % self.switch1_interf)
        self.vrs[0]['vr_sess'].execute("interface %s \n" % self.switch1_interf)
        self.step.genInfo("%s\n" % self.newLine)
        self.vrs[0]['vr_sess'].execute("%s\n" % self.newLine)
        time.sleep(5)
        self.vrs[0]['vr_sess'].execute("%s\n" % self.newLine)
        self.vrs[0]['vr_sess'].close()       
        
        return self.allowed
        
 
    def arista_tlan_DELETE_vlan2200_in_portConfig(self, x, originallow):
        self.vr_names = self.lan_switch1
        if len(self.vr_names) > 0:
            self.vrs = createSpecificVRInfo_1(self.vr_names)

        for key in list(self.switch2_tlan_appliance.keys()):
            if key == x:
                self.switch1_interf = self.switch2_tlan_appliance[key]
        self.step.genStep(" Following Appliance and Switch1 to change speed. ")
        self.step.genInfo(" Appliance interface = %s " % x)
        self.step.genInfo(" Switch1 interface = %s " % self.switch1_interf)    
    
        time.sleep(5)
        self.vrs[0]['vr_sess'].flush()        
        self.vrs[0]['vr_sess'].execute("config t\n")
        self.step.genInfo("interface %s\n" % self.switch1_interf)
        self.vrs[0]['vr_sess'].execute("interface %s\n" % self.switch1_interf)
        self.step.genInfo("%s\n" % originallow)
        self.vrs[0]['vr_sess'].execute("%s\n" % originallow)
        self.vrs[0]['vr_sess'].execute("%s\n" % originallow)
        self.vrs[0]['vr_sess'].close() 
 
 
 
    def nexus_twan_ADD_vlan2200_in_portConfig(self, x):      
        for key in list(self.switch1_twan_appliance.keys()):
            if key == x:
                self.switch1_interf = self.switch1_twan_appliance[key]
        self.step.genStep(" Following Appliance and Switch1. ")
        self.step.genInfo(" Appliance interface = %s " % x)
        self.step.genInfo(" Switch1 interface = %s " % self.switch1_interf)     

        self.vr_names = self.wan_switch1
        if len(self.vr_names) > 0:
                self.vrs = createSpecificVRInfo(self.vr_names)


        for y1 in range(5):
            self.vrs[0]['vr_sess'].flush()
            self.step.genInfo(" loop y1 = %s" % y1)
            self.step.genInfo(" switch1_interf = %s" % self.switch1_interf)
            #self.wanvrs_0['vr_sess'].flush()
            self.switchInfo = self.vrs[0]['vr_sess'].execute("sh run interface %s\n" % self.switch1_interf)
            self.step.genInfo(self.switchInfo)
            self.switchInfo = self.switchInfo.split('\n')
            self.step.genInfo(" ========================== ")
            self.step.genInfo(self.switchInfo)
            self.step.genInfo(" ========================== ")
            if len(self.switchInfo) > 9:
                break   
                                            
        self.switchInfo2 = [b1.strip('\r') for b1 in self.switchInfo]
        self.step.genInfo(list(self.switchInfo2))
        self.step.genInfo(" ========================== ")
                                       
        m1 = re.search('eth', self.switch1_interf)
        if m1 != None:
            self.getSlotPort = self.switch1_interf.strip('eth')
            self.step.genInfo(" getSlotPort = %s" % self.getSlotPort)
            self.find = "interface Ethernet"+self.getSlotPort
            self.step.genInfo(" find = %s" % self.find)
            for y2 in self.switchInfo2:
                if y2 == self.find:
                    self.index = self.switchInfo2.index(y2)
        self.switchOut1 = self.switchInfo2[self.index::]
        self.step.genInfo(self.switchOut1)
        for y3 in self.switchOut1:
            self.m1 = re.search('trunk allowed vlan', y3)
            if self.m1 != None:
                self.allowed = y3
        self.step.genInfo(" ======================= ")
        self.step.genInfo("origin allowed = %s" % self.allowed)  
        self.vrs[0]['vr_sess'].close()
        
        
        self.newLine = self.allowed+','+self.vlan_number
        for a in range(2):
            if len(self.vr_names) > 0:
                self.vrs = createSpecificVRInfo(self.vr_names)
            #time.sleep(5)
            self.vrs[0]['vr_sess'].flush()  
            self.step.genInfo("config t\n")           
            self.vrs[0]['vr_sess'].execute("config t\n")
            self.step.genInfo("interface %s\n" % self.switch1_interf)
            self.vrs[0]['vr_sess'].execute("interface %s\n" % self.switch1_interf)
            self.step.genInfo("%s\n" % self.newLine)
            self.vrs[0]['vr_sess'].execute("%s\n" % self.newLine)
            time.sleep(5)
            self.vrs[0]['vr_sess'].execute("%s\n" % self.newLine)
            self.vrs[0]['vr_sess'].close()
            
        return self.allowed
    

    def nexus_twan_DELETE_vlan2200_in_portConfig(self, x, originallow):
        self.vr_names = self.wan_switch1
        if len(self.vr_names) > 0:
                self.vrs = createSpecificVRInfo(self.vr_names)
                
        for key in list(self.switch1_twan_appliance.keys()):
            if key == x:
                self.switch1_interf = self.switch1_twan_appliance[key]
        self.step.genStep(" Following Appliance and Switch1. ")
        self.step.genInfo(" Appliance interface = %s " % x)
        self.step.genInfo(" Switch1 interface = %s " % self.switch1_interf) 

        time.sleep(5)
        self.vrs[0]['vr_sess'].flush()        
        self.vrs[0]['vr_sess'].execute("config t\n")
        self.step.genInfo("interface %s\n" % self.switch1_interf)
        self.vrs[0]['vr_sess'].execute("interface %s\n" % self.switch1_interf)
        self.step.genInfo("%s\n" % originallow)
        self.vrs[0]['vr_sess'].execute("%s\n" % originallow)
        self.vrs[0]['vr_sess'].execute("%s\n" % originallow)
        self.vrs[0]['vr_sess'].close()



    def cisco3850P_wan_ADD_vlan2200_in_portConfig(self, x):
                
        for key in list(self.switch3_wan_appliance.keys()):
            if key == x:
                self.switch1_interf = self.switch3_wan_appliance[key]
        self.step.genStep(" Following Appliance and Switch1. ")
        self.step.genInfo(" Appliance interface = %s " % x)
        self.step.genInfo(" Switch1 interface = %s " % self.switch1_interf)     

        self.vr_names = self.wan_switch2
        if len(self.vr_names) > 0:
                self.vrs = createSpecificVRInfo(self.vr_names)


        for y1 in range(5):
            self.vrs[0]['vr_sess'].flush()
            self.step.genInfo(" loop y1 = %s" % y1)
            self.step.genInfo(" switch1_interf = %s" % self.switch1_interf)
            #self.wanvrs_0['vr_sess'].flush()
            self.switchInfo = self.vrs[0]['vr_sess'].execute("sh run interface %s\n" % self.switch1_interf)
            self.step.genInfo(self.switchInfo)
            self.switchInfo = self.switchInfo.split('\n')
            self.step.genInfo(" ========================== ")
            self.step.genInfo(self.switchInfo)
            self.step.genInfo(" ========================== ")
            if len(self.switchInfo) > 9:
                break   
                                            
        self.switchInfo2 = [b1.strip('\r') for b1 in self.switchInfo]
        self.step.genInfo(list(self.switchInfo2))
        self.step.genInfo(" ========================== ")
                                       
        m1 = re.search('g', self.switch1_interf)
        if m1 != None:
            self.getSlotPort = self.switch1_interf.strip('g')
            self.find = "interface GigabitEthernet"+self.getSlotPort
            for y2 in self.switchInfo2:
                if y2 == self.find:
                    self.index = self.switchInfo2.index(y2)
        self.switchOut1 = self.switchInfo2[self.index::]
        self.step.genInfo(self.switchOut1)
        for y3 in self.switchOut1:
            self.m1 = re.search('trunk allowed vlan', y3)
            if self.m1 != None:
                self.allowed = y3
        self.step.genInfo(" ======================= ")
        self.step.genInfo("origin allowed = %s" % self.allowed) 
        self.vrs[0]['vr_sess'].close()
        
        self.newLine = self.allowed+','+self.vlan_number
        for a in range(2):
            if len(self.vr_names) > 0:
                self.vrs = createSpecificVRInfo(self.vr_names)
            #time.sleep(5)
            self.vrs[0]['vr_sess'].flush()  
            self.step.genInfo("config t\n")           
            self.vrs[0]['vr_sess'].execute("config t\n")
            self.step.genInfo("interface %s\n" % self.switch1_interf)
            self.vrs[0]['vr_sess'].execute("interface %s\n" % self.switch1_interf)
            self.step.genInfo("%s\n" % self.newLine)
            self.vrs[0]['vr_sess'].execute("%s\n" % self.newLine)
            time.sleep(5)
            self.vrs[0]['vr_sess'].execute("%s\n" % self.newLine)
            self.vrs[0]['vr_sess'].close()
            
        return self.allowed
    
    
    def cisco3850P_wan_DELETE_vlan2200_in_portConfig(self, x, originallow):
        self.vr_names = self.wan_switch2
        if len(self.vr_names) > 0:
                self.vrs = createSpecificVRInfo(self.vr_names)
                
        for key in list(self.switch3_wan_appliance.keys()):
            if key == x:
                self.switch1_interf = self.switch3_wan_appliance[key]
        self.step.genStep(" Following Appliance and Switch1. ")
        self.step.genInfo(" Appliance interface = %s " % x)
        self.step.genInfo(" Switch1 interface = %s " % self.switch1_interf) 

        time.sleep(5)
        self.vrs[0]['vr_sess'].flush()        
        self.vrs[0]['vr_sess'].execute("config t\n")
        self.step.genInfo("interface %s\n" % self.switch1_interf)
        self.vrs[0]['vr_sess'].execute("interface %s\n" % self.switch1_interf)
        self.step.genInfo("%s\n" % originallow)
        self.vrs[0]['vr_sess'].execute("%s\n" % originallow)
        self.vrs[0]['vr_sess'].execute("%s\n" % originallow)
        self.vrs[0]['vr_sess'].close()




    def cisco3850N_lan_admin_action(self, x, act1):
        
        for key in list(self.switch4_lan_appliance.keys()):
            if key == x:
                self.switch1_interf = self.switch4_lan_appliance[key]
        self.step.genStep(" Following Appliance and Switch1. ")
        self.step.genInfo(" Appliance interface = %s " % x)
        self.step.genInfo(" Switch1 interface = %s " % self.switch1_interf) 
        
            
        self.vr_names = self.lan_switch2
        if len(self.vr_names) > 0:
            self.vrs = createSpecificVRInfo(self.vr_names)   
        time.sleep(10)                
        self.vrs[0]['vr_sess'].flush()
        self.vrs[0]['vr_sess'].execute("config t\n")    
        self.step.genInfo("interface %s\n" % self.switch1_interf)
        self.vrs[0]['vr_sess'].execute("interface %s\n" % self.switch1_interf)
            
        self.step.genInfo("%s\n" % act1)
        self.vrs[0]['vr_sess'].execute("%s\n" % act1)
        self.vrs[0]['vr_sess'].execute("%s\n" % act1)
        self.vrs[0]['vr_sess'].close()   


    def delete_cisco3850P_vlan(self):
        for a1 in range(2):
            self.vr_names = self.wan_switch2
            if len(self.vr_names) > 0:
                self.vrs = createSpecificVRInfo(self.vr_names)   
            time.sleep(10)                    
            self.vrs[0]['vr_sess'].execute("config t\n")
            self.step.genInfo("no interface vlan2200\n")
            self.vrs[0]['vr_sess'].execute("no interface vlan2200 \n")    
            self.vrs[0]['vr_sess'].close()


    def delete_cisco3850N_vlan(self):
        for a1 in range(2):
            self.vr_names = self.lan_switch2
            if len(self.vr_names) > 0:
                self.vrs = createSpecificVRInfo(self.vr_names)   
            time.sleep(10)                    
            self.vrs[0]['vr_sess'].execute("config t\n")
            self.step.genInfo("no interface vlan2200\n")
            self.vrs[0]['vr_sess'].execute("no interface vlan2200 \n")    
            self.vrs[0]['vr_sess'].close()


    def cisco3850P_wan_admin_action(self, x, act1):
        
        for key in list(self.switch3_wan_appliance.keys()):
            if key == x:
                self.switch1_interf = self.switch3_wan_appliance[key]
        self.step.genStep(" Following Appliance and Switch1. ")
        self.step.genInfo(" Appliance interface = %s " % x)
        self.step.genInfo(" Switch1 interface = %s " % self.switch1_interf) 
        
            
        self.vr_names = self.wan_switch2
        if len(self.vr_names) > 0:
            self.vrs = createSpecificVRInfo(self.vr_names)   
        time.sleep(10)                
        self.vrs[0]['vr_sess'].flush()
        self.vrs[0]['vr_sess'].execute("config t\n")    
        self.step.genInfo("interface %s\n" % self.switch1_interf)
        self.vrs[0]['vr_sess'].execute("interface %s\n" % self.switch1_interf)
            
        self.step.genInfo("%s\n" % act1)
        self.vrs[0]['vr_sess'].execute("%s\n" % act1)
        self.vrs[0]['vr_sess'].execute("%s\n" % act1)
        self.vrs[0]['vr_sess'].close()    
           




    def config_nexus_vlan_admin_action(self,act1):
        for a1 in range(1):
            self.vr_names = self.wan_switch1
            if len(self.vr_names) > 0:
                self.vrs = createSpecificVRInfo(self.vr_names)   
            time.sleep(10)                
            self.vrs[0]['vr_sess'].flush()
            self.vrs[0]['vr_sess'].execute("config t\n")
            
            self.step.genInfo("interface vlan2200\n")
            self.vrs[0]['vr_sess'].execute("interface vlan2200\n")
            
            self.step.genInfo("%s\n" % act1)
            self.vrs[0]['vr_sess'].execute("%s\n" % act1)
            self.vrs[0]['vr_sess'].execute("%s\n" % act1)
            self.vrs[0]['vr_sess'].close()
            
            
    def config_arista_vlan_admin_action(self,act1):        
        for a1 in range(2):
            self.vr_names = self.lan_switch1
            if len(self.vr_names) > 0:
                self.vrs = createSpecificVRInfo_1(self.vr_names)   
            time.sleep(10)
            self.vrs[0]['vr_sess'].execute("enable\n")            
            self.vrs[0]['vr_sess'].execute("config t\n")        
        
            self.step.genInfo("interface vlan2200\n")
            self.vrs[0]['vr_sess'].execute("interface vlan2200\n")
        
            self.step.genInfo("%s\n" % act1)
            self.vrs[0]['vr_sess'].execute("%s\n" % act1)
            self.vrs[0]['vr_sess'].execute("%s\n" % act1)
            self.vrs[0]['vr_sess'].close()                
            
            
            
            


    def config_arista_tg_vlan_has_all(self, tginterf):
        for a1 in range(2):
            self.vr_names = self.lan_switch1
            if len(self.vr_names) > 0:
                self.vrs = createSpecificVRInfo_1(self.vr_names)   
            time.sleep(10)
            self.vrs[0]['vr_sess'].execute("enable\n")            
            self.vrs[0]['vr_sess'].execute("config t\n")        
        
            self.step.genInfo("interface %s\n" % tginterf)
            self.vrs[0]['vr_sess'].execute("interface %s\n" % tginterf)
        
            self.step.genInfo("%s\n" % self.arista_tg_all_allow_vlan)
            self.vrs[0]['vr_sess'].execute("%s\n" % self.arista_tg_all_allow_vlan)
            self.vrs[0]['vr_sess'].execute("%s\n" % self.arista_tg_all_allow_vlan)
            self.vrs[0]['vr_sess'].close()    



   
    def config_arista_tlan_has_tg_vlan(self, x):
    
        for key in list(self.all_appOriginDic1.keys()):         
            if key == x:
                self.v1 = self.all_appOriginDic1[key]

        self.step.genInfo("%s" % self.v1) 
        for key in list(self.switch2_tlan_appliance.keys()):
            if key == x:
                self.interf = self.switch2_tlan_appliance[key]
                
        self.vr_names = self.lan_switch1
        if len(self.vr_names) > 0:
            self.vrs = createSpecificVRInfo_1(self.vr_names)   
        time.sleep(10)
        self.vrs[0]['vr_sess'].execute("enable\n")            
        self.vrs[0]['vr_sess'].execute("config t\n")        
        
      
        self.step.genInfo("interface %s\n" % self.interf)
        self.vrs[0]['vr_sess'].execute("interface %s\n" % self.interf)
        
        self.step.genInfo("%s\n" % self.v1[-1])
        self.vrs[0]['vr_sess'].execute("%s\n" % self.v1[-1])
        self.vrs[0]['vr_sess'].close()


    def config_origin_cisco3850_5_portChannel1(self):
        self.step.genStep(" Config origin cisco3850_5 port-channel 1")
        for a1 in range(1):
            self.vr_names = self.lan_switch3
            if len(self.vr_names) > 0:
                self.vrs = createSpecificVRInfo(self.vr_names)   
            time.sleep(10)                
            self.vrs[0]['vr_sess'].flush()
            self.vrs[0]['vr_sess'].execute("config t\n")
            
            self.step.genInfo(" cisco3850_5_port_channel_name = %s" % self.cisco3850_5_portchannel1[0])
            self.step.genInfo("interface %s\n" % self.cisco3850_5_portchannel1[0])
            self.vrs[0]['vr_sess'].execute("interface %s\n" % self.cisco3850_5_portchannel1[0])
            self.vrs[0]['vr_sess'].execute("interface %s\n" % self.cisco3850_5_portchannel1[0])
            
            self.step.genInfo("no switchport\n")
            self.vrs[0]['vr_sess'].execute("no switchport\n")
            
            self.step.genInfo("switchport\n")
            self.vrs[0]['vr_sess'].execute("switchport\n")
                 
            for a2 in self.cisco3850_5_portchannel1[1::]:
                self.step.genInfo("%s\n" % a2 )
                self.vrs[0]['vr_sess'].execute("%s\n" % a2)
                self.vrs[0]['vr_sess'].execute("%s\n" % a2) 
             
            self.step.genInfo("no shut\n")
            self.vrs[0]['vr_sess'].execute("no shut\n" )
            self.vrs[0]['vr_sess'].execute("no shut\n" )
            self.vrs[0]['vr_sess'].close()            



    def config_cisco3850_5_portChannel1_by_different_vlan_number(self,x):
        if x != "2200":
            for key in list(self.cisco3850_5_ip_Dic.keys()):
                if key == x:
                    self.nativeVlan_ip = self.cisco3850_5_ip_Dic[key]
            self.step.genInfo(" nativeVlan_ip = %s" % self.nativeVlan_ip)  
            self.step.genInfo(self.cisco3850_5_native_vlan_Dic)       
            for key in list(self.cisco3850_5_native_vlan_Dic.keys()):
                if key == x:
                    self.nativeVlan_num = self.cisco3850_5_native_vlan_Dic[key]            
            self.step.genInfo(" inside cisco3850_5_config_ip_native_vlan - nativeVlan_num = %s" % self.nativeVlan_num)    
        else:
            self.nativeVlan_num = "2200"

        self.vr_names = self.lan_switch3
        if len(self.vr_names) > 0:
            self.vrs = createSpecificVRInfo(self.vr_names)   
        time.sleep(10)                
        self.vrs[0]['vr_sess'].flush()
        self.vrs[0]['vr_sess'].execute("config t\n")
            
        self.step.genInfo(" cisco3850_5_port_channel_name = %s" % self.cisco3850_5_portchannel1[0])
        self.step.genInfo("interface %s\n" % self.cisco3850_5_portchannel1[0])
        self.vrs[0]['vr_sess'].execute("interface %s\n" % self.cisco3850_5_portchannel1[0])
        self.vrs[0]['vr_sess'].execute("interface %s\n" % self.cisco3850_5_portchannel1[0])
        self.step.genInfo("no switchport\n")
        self.vrs[0]['vr_sess'].execute("no switchport\n")
            
        self.step.genInfo("switchport\n")
        self.vrs[0]['vr_sess'].execute("switchport\n")    
        self.vrs[0]['vr_sess'].execute("switchport\n")
        
        self.step.genInfo("switchport mode trunk\n")
        self.vrs[0]['vr_sess'].execute("switchport mode trunk\n")    
        self.vrs[0]['vr_sess'].execute("switchport mode trunk\n")
        
        self.step.genInfo("switchport trunk native vlan %s\n" % self.nativeVlan_num)
        self.vrs[0]['vr_sess'].execute("switchport trunk native vlan %s\n" % self.nativeVlan_num)    
        self.vrs[0]['vr_sess'].execute("switchport trunk native vlan %s\n" % self.nativeVlan_num)
        
        self.step.genInfo("switchport trunk allowed vlan %s\n" % self.nativeVlan_num)
        self.vrs[0]['vr_sess'].execute("switchport trunk allowed vlan %s\n" % self.nativeVlan_num)    
        self.vrs[0]['vr_sess'].execute("switchport trunk allowed vlan %s\n" % self.nativeVlan_num)        
        
        self.step.genInfo("no shut\n")
        self.vrs[0]['vr_sess'].execute("no shut\n" )
        self.vrs[0]['vr_sess'].execute("no shut\n" )
        self.vrs[0]['vr_sess'].close()         




    def config_cisco3850_4_portChannel1_by_different_vlan_number(self,x):
        if x != "2200":
            for key in list(self.cisco3850_4_ip_Dic.keys()):
                if key == x:
                    self.nativeVlan_ip = self.cisco3850_4_ip_Dic[key]
            self.step.genInfo(" nativeVlan_ip = %s" % self.nativeVlan_ip)  
            self.step.genInfo(self.cisco3850_4_native_vlan_Dic)       
            for key in list(self.cisco3850_4_native_vlan_Dic.keys()):
                if key == x:
                    self.nativeVlan_num = self.cisco3850_4_native_vlan_Dic[key]            
            self.step.genInfo(" inside cisco3850_4_config_ip_native_vlan - nativeVlan_num = %s" % self.nativeVlan_num)    
        else:
            self.nativeVlan_num = "2200"
            
        self.vr_names = self.wan_switch3
        if len(self.vr_names) > 0:
            self.vrs = createSpecificVRInfo(self.vr_names)   
        time.sleep(10)                
        self.vrs[0]['vr_sess'].flush()
        self.vrs[0]['vr_sess'].execute("config t\n")
            
        self.step.genInfo(" cisco3850_4_port_channel_name = %s" % self.cisco3850_4_portchannel1[0])
        self.step.genInfo("interface %s\n" % self.cisco3850_4_portchannel1[0])
        self.vrs[0]['vr_sess'].execute("interface %s\n" % self.cisco3850_4_portchannel1[0])
        self.vrs[0]['vr_sess'].execute("interface %s\n" % self.cisco3850_4_portchannel1[0])
        self.step.genInfo("no switchport\n")
        self.vrs[0]['vr_sess'].execute("no switchport\n")
            
        self.step.genInfo("switchport\n")
        self.vrs[0]['vr_sess'].execute("switchport\n")    
        self.vrs[0]['vr_sess'].execute("switchport\n")
        
        self.step.genInfo("switchport mode trunk\n")
        self.vrs[0]['vr_sess'].execute("switchport mode trunk\n")    
        self.vrs[0]['vr_sess'].execute("switchport mode trunk\n")
        
        self.step.genInfo("switchport trunk native vlan %s\n" % self.nativeVlan_num)
        self.vrs[0]['vr_sess'].execute("switchport trunk native vlan %s\n" % self.nativeVlan_num)    
        self.vrs[0]['vr_sess'].execute("switchport trunk native vlan %s\n" % self.nativeVlan_num)
        
        self.step.genInfo("switchport trunk allowed vlan %s\n" % self.nativeVlan_num)
        self.vrs[0]['vr_sess'].execute("switchport trunk allowed vlan %s\n" % self.nativeVlan_num)    
        self.vrs[0]['vr_sess'].execute("switchport trunk allowed vlan %s\n" % self.nativeVlan_num)        
        
        self.step.genInfo("no shut\n")
        self.vrs[0]['vr_sess'].execute("no shut\n" )
        self.vrs[0]['vr_sess'].execute("no shut\n" )
        self.vrs[0]['vr_sess'].close() 


    def config_origin_cisco3850_4_portChannel1(self):
        self.step.genStep(" Config origin cisco3850_4 port-channel 1")
        for a1 in range(1):
            self.vr_names = self.wan_switch3
            if len(self.vr_names) > 0:
                self.vrs = createSpecificVRInfo(self.vr_names)   
            time.sleep(10)                
            self.vrs[0]['vr_sess'].flush()
            self.vrs[0]['vr_sess'].execute("config t\n")
            
            self.step.genInfo(" cisco3850_4_port_channel_name = %s" % self.cisco3850_4_portchannel1[0])
            self.step.genInfo("interface %s\n" % self.cisco3850_4_portchannel1[0])
            self.vrs[0]['vr_sess'].execute("interface %s\n" % self.cisco3850_4_portchannel1[0])
            self.vrs[0]['vr_sess'].execute("interface %s\n" % self.cisco3850_4_portchannel1[0])
            
            self.step.genInfo("no switchport\n")
            self.vrs[0]['vr_sess'].execute("no switchport\n")
            
            self.step.genInfo("switchport\n")
            self.vrs[0]['vr_sess'].execute("switchport\n")
                 
            for a2 in self.cisco3850_4_portchannel1[1::]:
                self.step.genInfo("%s\n" % a2 )
                self.vrs[0]['vr_sess'].execute("%s\n" % a2)
                self.vrs[0]['vr_sess'].execute("%s\n" % a2) 
             
            self.step.genInfo("no shut\n")
            self.vrs[0]['vr_sess'].execute("no shut\n" )
            self.vrs[0]['vr_sess'].execute("no shut\n" )
            self.vrs[0]['vr_sess'].close()            





    def config_origin_nexus_portChannel3070(self):
        self.step.genStep(" Config origin nexus port-channel 3070")
        for a1 in range(1):
            self.vr_names = self.wan_switch1
            if len(self.vr_names) > 0:
                self.vrs = createSpecificVRInfo(self.vr_names)   
            time.sleep(10)                
            self.vrs[0]['vr_sess'].flush()
            self.vrs[0]['vr_sess'].execute("config t\n")
            
            self.step.genInfo(" nexus_port_channel_name = %s" % self.nexus_port_channel_name[0])
            self.step.genInfo("interface %s\n" % self.nexus_port_channel_name[0])
            self.vrs[0]['vr_sess'].execute("interface %s\n" % self.nexus_port_channel_name[0])
            self.vrs[0]['vr_sess'].execute("interface %s\n" % self.nexus_port_channel_name[0])
            
            self.step.genInfo("no switchport\n")
            self.vrs[0]['vr_sess'].execute("no switchport\n")
            
            self.step.genInfo("switchport\n")
            self.vrs[0]['vr_sess'].execute("switchport\n")
            
            
            
            for a2 in self.origin_nexus_portchannel3070_ALL:
                self.step.genInfo("%s\n" % a2 )
                self.vrs[0]['vr_sess'].execute("%s\n" % a2)
                self.vrs[0]['vr_sess'].execute("%s\n" % a2) 
             
            self.step.genInfo("no shut\n")
            self.vrs[0]['vr_sess'].execute("no shut\n" )
            self.vrs[0]['vr_sess'].execute("no shut\n" )
            self.vrs[0]['vr_sess'].close()        



    def config_origin_arista_portChannel810(self):        
        for a1 in range(2):
            self.vr_names = self.lan_switch1
            if len(self.vr_names) > 0:
                self.vrs = createSpecificVRInfo_1(self.vr_names)   
            time.sleep(10)
            self.vrs[0]['vr_sess'].execute("enable\n")            
            self.vrs[0]['vr_sess'].execute("config t\n")
            
            self.step.genInfo(" arista_port_channel_name = %s" % self.arista_port_channel_name[0])
            self.step.genInfo("interface %s\n" % self.arista_port_channel_name[0])
            self.vrs[0]['vr_sess'].execute("interface %s\n" % self.arista_port_channel_name[0])
            self.vrs[0]['vr_sess'].execute("interface %s\n" % self.arista_port_channel_name[0])
            
            self.step.genInfo("no switchport\n")
            self.vrs[0]['vr_sess'].execute("no switchport\n")
            
            self.step.genInfo("switchport\n")
            self.vrs[0]['vr_sess'].execute("switchport\n")
            
            for a2 in self.origin_arista_portchannel810_ALL:
                self.step.genInfo("%s\n" % a2 )
                self.vrs[0]['vr_sess'].execute("%s\n" % a2)
                self.vrs[0]['vr_sess'].execute("%s\n" % a2) 
             
            self.step.genInfo("no shut\n")
            self.vrs[0]['vr_sess'].execute("no shut\n" )
            self.vrs[0]['vr_sess'].execute("no shut\n" )
            self.vrs[0]['vr_sess'].close()                    
            
 
    def delete_cisco3850P_vlan(self):
        for a1 in range(2):
            self.vr_names = self.wan_switch2
            if len(self.vr_names) > 0:
                self.vrs = createSpecificVRInfo(self.vr_names)   
            time.sleep(10)                    
            self.vrs[0]['vr_sess'].execute("config t\n")
            self.step.genInfo("no interface vlan2200\n")
            self.vrs[0]['vr_sess'].execute("no interface vlan2200 \n")  
            self.vrs[0]['vr_sess'].execute("no vlan 2200\n")
            self.vrs[0]['vr_sess'].close()


    def delete_cisco3850_4_vlan(self):
        for a1 in range(2):
            self.vr_names = self.wan_switch3
            if len(self.vr_names) > 0:
                self.vrs = createSpecificVRInfo(self.vr_names)   
            time.sleep(10)                    
            self.vrs[0]['vr_sess'].execute("config t\n")
            self.step.genInfo("no interface vlan2200\n")
            self.vrs[0]['vr_sess'].execute("no interface vlan2200 \n")  
            self.vrs[0]['vr_sess'].execute("no vlan 2200\n")
            self.vrs[0]['vr_sess'].close()




    def delete_cisco3850N_vlan(self):
        for a1 in range(2):
            self.vr_names = self.lan_switch2
            if len(self.vr_names) > 0:
                self.vrs = createSpecificVRInfo(self.vr_names)   
            time.sleep(10)                    
            self.vrs[0]['vr_sess'].execute("config t\n")
            self.step.genInfo("no interface vlan2200\n")
            self.vrs[0]['vr_sess'].execute("no interface vlan2200 \n")    
            self.vrs[0]['vr_sess'].execute("no vlan 2200\n")
            self.vrs[0]['vr_sess'].close()


    def delete_cisco3850_5_vlan(self):
        for a1 in range(2):
            self.vr_names = self.lan_switch3
            if len(self.vr_names) > 0:
                self.vrs = createSpecificVRInfo(self.vr_names)   
            time.sleep(10)                    
            self.vrs[0]['vr_sess'].execute("config t\n")
            self.step.genInfo("no interface vlan2200\n")
            self.vrs[0]['vr_sess'].execute("no interface vlan2200 \n")    
            self.vrs[0]['vr_sess'].execute("no vlan 2200\n")
            self.vrs[0]['vr_sess'].close()



    def delete_nexus_vlan(self):
        for a1 in range(2):
            self.vr_names = self.wan_switch1
            if len(self.vr_names) > 0:
                self.vrs = createSpecificVRInfo(self.vr_names)   
            time.sleep(10)                    
            self.vrs[0]['vr_sess'].execute("config t\n")
            self.step.genInfo("no interface vlan2200\n")
            self.vrs[0]['vr_sess'].execute("no interface vlan2200 \n") 
            self.vrs[0]['vr_sess'].execute("no vlan 2200\n")
            self.vrs[0]['vr_sess'].close()
            
            
    def delete_arista_vlan(self):        
        for a1 in range(2):
            self.vr_names = self.lan_switch1
            if len(self.vr_names) > 0:
                self.vrs = createSpecificVRInfo_1(self.vr_names)   
            time.sleep(10)
            self.vrs[0]['vr_sess'].execute("enable\n")            
            self.vrs[0]['vr_sess'].execute("config t\n")
            self.step.genInfo("no interface vlan2200\n" )
            self.vrs[0]['vr_sess'].execute("no interface vlan2200\n")
            self.vrs[0]['vr_sess'].execute("no vlan 2200\n")
            self.vrs[0]['vr_sess'].close()


    def config_nexus_AsVlanNextHop_reach_arista(self, aristaip):
        for a1 in range(2):
            self.vr_names = self.wan_switch1
            if len(self.vr_names) > 0:
                self.vrs = createSpecificVRInfo(self.vr_names)   
            time.sleep(10)                    
            self.vrs[0]['vr_sess'].execute("config t\n")
            self.step.genInfo((("ip route %s 255.255.255.0 %s\n")) % (aristaip, self.app_vlan_ip))
            self.vrs[0]['vr_sess'].execute((("ip route %s 255.255.255.0 %s\n")) % (aristaip, self.app_vlan_ip))
            #self.step.genInfo("%s\n" % self.twan_nexus_portchannel3070_0)
            #self.vrs[0]['vr_sess'].execute("%s\n" % self.twan_nexus_portchannel3070_0)
            #self.step.genInfo("%s\n" % self.twan_nexus_portchannel3070_1)
            #self.vrs[0]['vr_sess'].execute("%s\n" % self.twan_nexus_portchannel3070_1)
            
            self.vrs[0]['vr_sess'].close()
                    

    def config_arista_reach_nexus_Vlan(self, lannexthop):
        for a1 in range(2):
            self.vr_names = self.lan_switch1
            if len(self.vr_names) > 0:
                self.vrs = createSpecificVRInfo_1(self.vr_names)   
            time.sleep(10)
            self.vrs[0]['vr_sess'].execute("enable\n")            
            self.vrs[0]['vr_sess'].execute("config t\n")
            self.step.genInfo("no interface vlan2200\n" )
            self.vrs[0]['vr_sess'].execute("no interface vlan2200\n")
            self.step.genInfo((("ip route %s 255.255.255.0 %s")) % (self.vlan_ipwith_0, lannexthop))
            self.vrs[0]['vr_sess'].execute((("ip route %s 255.255.255.0 %s")) % (self.vlan_ipwith_0, lannexthop))
            #self.step.genInfo("%s\n" % self.twan_nexus_portchannel3070_0)
            #self.vrs[0]['vr_sess'].execute("%s\n" % self.twan_nexus_portchannel3070_0)
            #self.step.genInfo("%s\n" % self.twan_nexus_portchannel3070_1)
            #self.vrs[0]['vr_sess'].execute("%s\n" % self.twan_nexus_portchannel3070_1)
            
            self.vrs[0]['vr_sess'].close()



    def delete_appliance_LinkAggregation(self):
        self.step.genStep(" Delete Link Aggregation. ")
        linkA = {}
        appliancePostBySp(RestURL.LINK_BONDING, linkA, self.sps[0]) 
    

    def config_appliance_LinkAggregtion_oneMember_LACP(self, y, x,speed1):
        self.verS = self.check_version_92()
        
        if self.verS == 0:
            self.step.genInfo("Below version 92, no LACP implement. LACP only above 92.")

        else:
            linkA = {
            y: {
            "portlist": x,
            "mtu": "1500",
            "mode": 4,
            "lacpRate": speed1,
            "lacpSystemPriority": 65535,
            "lacpComment": ""
            },
            "isforceDelete": True
            }        


        self.step.genInfo(json.dumps(linkA, indent=4))
        appliancePostBySp(RestURL.LINK_BONDING, linkA, self.sps[0])  


    

    def config_appliance_LinkAggregtion_oneMember(self, y, x):
        self.verS = self.check_version_92()
        
        if self.verS == 0:
            self.step.genStep(" Config appliance one member link bonding %s" % y) 
            linkA = {
                y: {
                "self": y,
                "comment": "",
                "lacp_rate": "slow",
                "lacp_sys_prio": 65535,
                "mode": 2,
                "mtu": 1500,
                "portlist": x
                },
                "isforceDelete": True
            }

        else:
            linkA = {
            y: {
            "portlist": x,
            "mtu": "1500",
            "mode": 2,
            "lacpRate": "slow",
            "lacpSystemPriority": 65535,
            "lacpComment": ""
            },
            "isforceDelete": True
            }        


        self.step.genInfo(json.dumps(linkA, indent=4))
        appliancePostBySp(RestURL.LINK_BONDING, linkA, self.sps[0])    


    def config_appliance_LinkAggregtion_multipleMember(self, y, allm):
        self.verS = self.check_version_92()
        self.step.genStep(" Config appliance multiple member link bonding %s" % y)  
        x =""
        for a1 in allm:
            aindx = allm.index(a1)
            if aindx == 0:
            #if a1 == "tlan0":
                x = a1
            else:
                x = a1+','+x
                self.step.genInfo(" **** add x = %s" % x)
                
        x = str(x)
        
        if self.verS == 0:
            linkA = {
                y: {
                "self": y,
                "comment": "",
                "lacp_rate": "slow",
                "lacp_sys_prio": 65535,
                "mode": 2,
                "mtu": 1500,
                "portlist": x
                },
                "isforceDelete": True
            }
        else:
            linkA = {
            y: {
            "portlist": x,
            "mtu": "1500",
            "mode": 2,
            "lacpRate": "slow",
            "lacpSystemPriority": 65535,
            "lacpComment": ""
            },
            "isforceDelete": True
            }                
        
 
        self.step.genInfo(json.dumps(linkA, indent=4))
        appliancePostBySp(RestURL.LINK_BONDING, linkA, self.sps[0]) 

    def config_appliance_LinkAggregtion_multipleMember_LACP(self, y, allm, speed):
        self.verS = self.check_version_92()
        self.step.genStep(" Config appliance multiple member link bonding %s" % y)  
        x =""
        for a1 in allm:
            aindx = allm.index(a1)
            if aindx == 0:
            #if a1 == "tlan0":
                x = a1
            else:
                x = a1+','+x
                self.step.genInfo(" **** add x = %s" % x)
                
        x = str(x)
        
        if self.verS == 0:
            linkA = {
                y: {
                "self": y,
                "comment": "",
                "lacp_rate": speed,
                "lacp_sys_prio": 65535,
                "mode": 4,
                "mtu": 1500,
                "portlist": x
                },
                "isforceDelete": True
            }
        else:
            linkA = {
            y: {
            "portlist": x,
            "mtu": "1500",
            "mode": 4,
            "lacpRate": speed,
            "lacpSystemPriority": 65535,
            "lacpComment": ""
            },
            "isforceDelete": True
            }                
        
 
        self.step.genInfo(json.dumps(linkA, indent=4))
        appliancePostBySp(RestURL.LINK_BONDING, linkA, self.sps[0]) 




    def back_origin_nexus_portchannel_3070(self):
        for a1 in range(2):
            self.vr_names = self.wan_switch1
            if len(self.vr_names) > 0:
                self.vrs = createSpecificVRInfo(self.vr_names)   
            time.sleep(10)                    
            self.vrs[0]['vr_sess'].execute("config t\n")
            self.step.genInfo("interface %s\n" % self.nexus_port_channel_name[0])
            self.vrs[0]['vr_sess'].execute("interface %s \n" % self.nexus_port_channel_name[0])
            self.step.genInfo("%s\n" % self.twan_nexus_portchannel3070_0)
            self.vrs[0]['vr_sess'].execute("%s\n" % self.twan_nexus_portchannel3070_0)
            self.step.genInfo("%s\n" % self.twan_nexus_portchannel3070_1)
            self.vrs[0]['vr_sess'].execute("%s\n" % self.twan_nexus_portchannel3070_1)
            self.step.genInfo("%s\n" % self.twan_nexus_portchannel3070_2)
            self.vrs[0]['vr_sess'].execute("%s\n" % self.twan_nexus_portchannel3070_2)
            self.step.genInfo("%s\n" % self.twan_nexus_portchannel3070_allow)
            self.vrs[0]['vr_sess'].execute("%s\n" % self.twan_nexus_portchannel3070_allow)
            
            self.vrs[0]['vr_sess'].close()
            
            
    def back_origin_arista_portchannel_810(self):
        for a1 in range(2):
            self.vr_names = self.lan_switch1
            if len(self.vr_names) > 0:
                self.vrs = createSpecificVRInfo_1(self.vr_names)   
            time.sleep(10)  

            self.vrs[0]['vr_sess'].execute("enable\n")
            self.step.genInfo("enable")
        
            self.vrs[0]['vr_sess'].execute("config t\n")
            self.step.genInfo("interface %s\n" % self.arista_port_channel_name[0])
            self.vrs[0]['vr_sess'].execute("interface %s" % self.arista_port_channel_name[0])
            self.step.genInfo("%s \n" % self.arista_portchannel810_0)
            self.vrs[0]['vr_sess'].execute("%s \n" % self.arista_portchannel810_0)
            self.step.genInfo("%s \n" % self.arista_portchannel810_1)
            self.vrs[0]['vr_sess'].execute("%s \n" % self.arista_portchannel810_1)
            self.step.genInfo("%s \n" % self.arista_portchannel810_2)
            self.vrs[0]['vr_sess'].execute("%s \n" % self.arista_portchannel810_2)  
            
            self.step.genInfo("%s \n" % self.arista_portchannel810_3)
            self.vrs[0]['vr_sess'].execute("%s \n" % self.arista_portchannel810_3)
            self.step.genInfo("%s \n" % self.arista_portchannel810_allow_all)
            self.vrs[0]['vr_sess'].execute("%s \n" % self.arista_portchannel810_allow_all)
            
            self.vrs[0]['vr_sess'].close()            




    def reset_nexus_native_VLAN_interface(self, x):
        for a1 in range(2):
            self.vr_names = self.wan_switch1
            if len(self.vr_names) > 0:
                self.vrs = createSpecificVRInfo(self.vr_names)   
            time.sleep(10)                    
            self.vrs[0]['vr_sess'].execute("config t\n")
            self.step.genInfo("interface %s\n" % self.switch1_interf)
            self.vrs[0]['vr_sess'].execute("interface %s \n" % self.switch1_interf)
            self.step.genInfo("shut \n")
            self.vrs[0]['vr_sess'].execute("shut \n")
            self.step.genInfo("no shut \n")
            self.vrs[0]['vr_sess'].execute("no shut \n")
            self.vrs[0]['vr_sess'].close()    



    def reset_nexus_native_interface(self, x):
        for key in list(self.switch1_twan_appliance.keys()):
            if key == x:
                self.switch1_interf = self.switch1_twan_appliance[key]
        self.step.genStep(" Following Appliance and Switch1. ")
        self.step.genInfo(" Appliance interface = %s " % x)
        self.step.genInfo(" Switch1 interface = %s " % self.switch1_interf)    
        
        for a1 in range(2):
            self.vr_names = self.wan_switch1
            if len(self.vr_names) > 0:
                self.vrs = createSpecificVRInfo(self.vr_names)   
            time.sleep(10)                    
            self.vrs[0]['vr_sess'].execute("config t\n")
            self.step.genInfo("interface %s\n" % self.switch1_interf)
            self.vrs[0]['vr_sess'].execute("interface %s \n" % self.switch1_interf)
            self.step.genInfo("shut \n")
            self.vrs[0]['vr_sess'].execute("shut \n")
            self.step.genInfo("no shut \n")
            self.vrs[0]['vr_sess'].execute("no shut \n")
            self.vrs[0]['vr_sess'].close()    


    def reset_arista_native_interface(self, x):
        for key in list(self.switch2_tlan_appliance.keys()):
            if key == x:
                self.switch1_interf = self.switch2_tlan_appliance[key]

        for a1 in range(2):
            self.vr_names = self.lan_switch1
            if len(self.vr_names) > 0:
                self.vrs = createSpecificVRInfo_1(self.vr_names)   
            time.sleep(10)  
            self.vrs[0]['vr_sess'].execute("enable\n")            
            self.vrs[0]['vr_sess'].execute("config t\n")
            self.step.genInfo("interface %s\n" % self.switch1_interf)
            self.vrs[0]['vr_sess'].execute("interface %s \n" % self.switch1_interf)
            self.step.genInfo("shut \n")
            self.vrs[0]['vr_sess'].execute("shut \n")
            self.step.genInfo("no shut \n")
            self.vrs[0]['vr_sess'].execute("no shut \n")
            self.vrs[0]['vr_sess'].close()                    



    def ping_link_Aggregation_nexthop(self, ipad, nexthop):
        self.out1 = self.spsessions[0].execute("ping -I %s %s -c 5" % (ipad, nexthop))
        self.step.genInfo(self.out1)
        self.m1 = re.search('0\% packet loss', self.out1)
        if self.m1 != None:
            self.step.genInfo(' PING WORK ')
        else:
            raise AssertionError(" PING NOT WORK")  




    def shutDown_tlan_arista_port(self, x):
        for key in list(self.switch2_tlan_appliance.keys()):
            if key == x:
                self.switch1_interf = self.switch2_tlan_appliance[key]
        self.step.genStep(" Following Appliance and Switch1. ")
        self.step.genInfo(" Appliance interface = %s " % x)
        self.step.genInfo(" Switch1 interface = %s " % self.switch1_interf)    
        self.step.genStep(" HERE SHUT DOWN %s" % self.switch1_interf)
        for a1 in range(2):
            self.vr_names = self.lan_switch1
            if len(self.vr_names) > 0:
                self.vrs = createSpecificVRInfo_1(self.vr_names)   
            time.sleep(10)  
            self.vrs[0]['vr_sess'].execute("enable\n")            
            self.vrs[0]['vr_sess'].execute("config t\n")
            self.step.genInfo("interface %s\n" % self.switch1_interf)
            self.vrs[0]['vr_sess'].execute("interface %s \n" % self.switch1_interf)
            self.step.genInfo("shut \n")
            self.vrs[0]['vr_sess'].execute("shut \n")
            self.vrs[0]['vr_sess'].close()    



    def NoShut_tlan_arista_port(self, x):
        for key in list(self.switch2_tlan_appliance.keys()):
            if key == x:
                self.switch1_interf = self.switch2_tlan_appliance[key]
        self.step.genStep(" Following Appliance and Switch1. ")
        self.step.genInfo(" Appliance interface = %s " % x)
        self.step.genInfo(" Switch1 interface = %s " % self.switch1_interf)    
        self.step.genStep(" HERE NO SHUT DOWN %s" % self.switch1_interf)
        for a1 in range(2):
            self.vr_names = self.lan_switch1
            if len(self.vr_names) > 0:
                self.vrs = createSpecificVRInfo_1(self.vr_names)   
            time.sleep(10)  
            self.vrs[0]['vr_sess'].execute("enable\n")            
            self.vrs[0]['vr_sess'].execute("config t\n")
            self.step.genInfo("interface %s\n" % self.switch1_interf)
            self.vrs[0]['vr_sess'].execute("interface %s \n" % self.switch1_interf)
            self.step.genInfo("no shut \n")
            self.vrs[0]['vr_sess'].execute("no shut \n")
            self.vrs[0]['vr_sess'].close()    









    def shutDown_twan_nexus_port(self, x):
        for key in list(self.switch1_twan_appliance.keys()):
            if key == x:
                self.switch1_interf = self.switch1_twan_appliance[key]
        self.step.genStep(" Following Appliance and Switch1. ")
        self.step.genInfo(" Appliance interface = %s " % x)
        self.step.genInfo(" Switch1 interface = %s " % self.switch1_interf)    
        self.step.genStep(" HERE SHUT DOWN %s" % self.switch1_interf)
        for a1 in range(2):
            self.vr_names = self.wan_switch1
            if len(self.vr_names) > 0:
                self.vrs = createSpecificVRInfo(self.vr_names)   
            time.sleep(10)                    
            self.vrs[0]['vr_sess'].execute("config t\n")
            self.step.genInfo("interface %s\n" % self.switch1_interf)
            self.vrs[0]['vr_sess'].execute("interface %s \n" % self.switch1_interf)
            self.step.genInfo("shut \n")
            self.vrs[0]['vr_sess'].execute("shut \n")
            self.vrs[0]['vr_sess'].close()    



    def NoShut_twan_nexus_port(self, x):
        for key in list(self.switch1_twan_appliance.keys()):
            if key == x:
                self.switch1_interf = self.switch1_twan_appliance[key]
        self.step.genStep(" Following Appliance and Switch1. ")
        self.step.genInfo(" Appliance interface = %s " % x)
        self.step.genInfo(" Switch1 interface = %s " % self.switch1_interf)    
        self.step.genStep(" HERE NO SHUT DOWN %s" % self.switch1_interf)
        for a1 in range(2):
            self.vr_names = self.wan_switch1
            if len(self.vr_names) > 0:
                self.vrs = createSpecificVRInfo(self.vr_names)   
            time.sleep(10)                    
            self.vrs[0]['vr_sess'].execute("config t\n")
            self.step.genInfo("interface %s\n" % self.switch1_interf)
            self.vrs[0]['vr_sess'].execute("interface %s \n" % self.switch1_interf)
            self.step.genInfo("no shut \n")
            self.vrs[0]['vr_sess'].execute("no shut \n")
            self.vrs[0]['vr_sess'].close()    



    def config_wan_cisco3850_4_vlan2200(self):
        
        self.step.genStep(" Config vlan 2200 in switch ")
        self.vr_names = self.wan_switch3
        if len(self.vr_names) > 0:
            self.vrs = createSpecificVRInfo(self.vr_names)
        time.sleep(10)
    
        self.vrs[0]['vr_sess'].flush()
        self.vrs[0]['vr_sess'].execute("config t\n")
        self.vrs[0]['vr_sess'].execute("vlan 2200\n")
        self.vrs[0]['vr_sess'].execute("state active\n")
    
        self.vrs[0]['vr_sess'].execute("interface vlan2200\n")
        self.step.genInfo((("ip address %s 255.255.255.0\n")) % self.switch_vlan_ip)
        self.vrs[0]['vr_sess'].execute((("ip address %s 255.255.255.0\n")) % self.switch_vlan_ip)
        self.vrs[0]['vr_sess'].execute("no shut\n")
        self.vrs[0]['vr_sess'].execute("no shut\n")
        self.vrs[0]['vr_sess'].execute("no shut\n")
        self.vrs[0]['vr_sess'].close()



    def config_lan_cisco3850_5_vlan2200(self):
        
        self.step.genStep(" Config vlan 2200 in switch ")
        self.vr_names = self.lan_switch3
        if len(self.vr_names) > 0:
            self.vrs = createSpecificVRInfo(self.vr_names)
        time.sleep(10)
    
        self.vrs[0]['vr_sess'].flush()
        self.vrs[0]['vr_sess'].execute("config t\n")
        self.vrs[0]['vr_sess'].execute("vlan 2200\n")
        self.vrs[0]['vr_sess'].execute("state active\n")
        self.vrs[0]['vr_sess'].execute("state active\n")
        self.vrs[0]['vr_sess'].execute("no shut\n")
        self.vrs[0]['vr_sess'].execute("no shut\n")
        
        self.vrs[0]['vr_sess'].execute("interface vlan2200\n")
        self.step.genInfo((("ip address %s 255.255.255.0\n")) % self.switch_vlan_ip)
        self.vrs[0]['vr_sess'].execute((("ip address %s 255.255.255.0\n")) % self.switch_vlan_ip)
        self.vrs[0]['vr_sess'].execute("no shut\n")
        self.vrs[0]['vr_sess'].execute("no shut\n")
        self.vrs[0]['vr_sess'].execute("no shut\n")
        self.vrs[0]['vr_sess'].close()




    def config_wan_cisco3850P_vlan2200(self):
        
        self.step.genStep(" Config vlan 2200 in switch ")
        self.vr_names = self.wan_switch2
        if len(self.vr_names) > 0:
            self.vrs = createSpecificVRInfo(self.vr_names)
        time.sleep(10)
    
        self.vrs[0]['vr_sess'].flush()
        self.vrs[0]['vr_sess'].execute("config t\n")
        self.vrs[0]['vr_sess'].execute("vlan 2200\n")
        self.vrs[0]['vr_sess'].execute("state active\n")
    
        self.vrs[0]['vr_sess'].execute("interface vlan2200\n")
        self.step.genInfo((("ip address %s 255.255.255.0\n")) % self.switch_vlan_ip)
        self.vrs[0]['vr_sess'].execute((("ip address %s 255.255.255.0\n")) % self.switch_vlan_ip)
        self.vrs[0]['vr_sess'].execute("no shut\n")
        self.vrs[0]['vr_sess'].execute("no shut\n")
        self.vrs[0]['vr_sess'].execute("no shut\n")
        self.vrs[0]['vr_sess'].close()
 

    def config_lan_cisco3850N_vlan2200(self):
        
        self.step.genStep(" Config vlan 2200 in switch ")
        self.vr_names = self.lan_switch2
        if len(self.vr_names) > 0:
            self.vrs = createSpecificVRInfo(self.vr_names)
        time.sleep(10)
    
        self.vrs[0]['vr_sess'].flush()
        self.vrs[0]['vr_sess'].execute("config t\n")
        self.vrs[0]['vr_sess'].execute("vlan 2200\n")
        self.vrs[0]['vr_sess'].execute("state active\n")
    
        self.vrs[0]['vr_sess'].execute("interface vlan2200\n")
        self.step.genInfo((("ip address %s 255.255.255.0\n")) % self.switch_vlan_ip)
        self.vrs[0]['vr_sess'].execute((("ip address %s 255.255.255.0\n")) % self.switch_vlan_ip)
        self.vrs[0]['vr_sess'].execute("no shut\n")
        self.vrs[0]['vr_sess'].execute("no shut\n")
        self.vrs[0]['vr_sess'].execute("no shut\n")
        self.vrs[0]['vr_sess'].close()


    def config_tlan_arista_vlan2200(self):
        self.step.genStep(" Config vlan 2200 in switch ")
        self.vr_names = self.lan_switch1
        if len(self.vr_names) > 0:
            self.vrs = createSpecificVRInfo_1(self.vr_names)
        time.sleep(10)
    
        self.vrs[0]['vr_sess'].flush()
        self.vrs[0]['vr_sess'].execute("enable t\n")
        self.vrs[0]['vr_sess'].execute("config t\n")
        self.vrs[0]['vr_sess'].execute("vlan 2200\n")
        self.vrs[0]['vr_sess'].execute("state active\n")
    
        self.vrs[0]['vr_sess'].execute("interface vlan2200\n")
        self.switch_vlan_ip_mask = self.switch_vlan_ip+'/24'
        self.vrs[0]['vr_sess'].execute("ip address %s \n" % self.switch_vlan_ip_mask)
        self.vrs[0]['vr_sess'].execute("no shut\n")
        self.vrs[0]['vr_sess'].close()    

    
    def config_Aruba8325_Fiber_Wan_vlan2200(self):       
        self.step.genStep(" Config vlan 2200 in switch ")
        self.vr_names = self.wan_switch4
        if len(self.vr_names) > 0:
            self.vrs = createSpecificVRInfo(self.vr_names)
        time.sleep(10)
    
        self.vrs[0]['vr_sess'].flush()
        self.vrs[0]['vr_sess'].execute("config t\n")
        self.vrs[0]['vr_sess'].execute("vlan 2200\n")
        #self.vrs[0]['vr_sess'].execute("state active\n")
        self.vrs[0]['vr_sess'].execute("no shut\n")
        self.vrs[0]['vr_sess'].execute("interface vlan2200\n")
        self.step.genInfo((("ip address %s 255.255.255.0\n")) % self.switch_vlan_ip)
        self.vrs[0]['vr_sess'].execute((("ip address %s 255.255.255.0\n")) % self.switch_vlan_ip)
        self.vrs[0]['vr_sess'].execute("no shut\n")
        self.vrs[0]['vr_sess'].execute("no shut\n")
        #self.vrs[0]['vr_sess'].execute("no shut\n")
        self.vrs[0]['vr_sess'].close()

    
    def add_Aruba8325_Fiber_Wan_vlan2200(self,x):       
        self.step.genStep(" Add vlan 2200 in switch ")        
        for key in list(self.Aruba8325_Fiber_Wan_vlan_dic1.keys()):
            if key == x:
                self.switch1_interf = self.Aruba8325_Fiber_Wan_vlan_dic1[key][0]
                self.vlan_num = self.Aruba8325_Fiber_Wan_vlan_dic1[key][1]
                self.step.genInfo("The current interface = %s" % x)
                self.step.genInfo(" vlan number = %s" % self.vlan_num)        
                self.add_vlan = 'vlan trunk allowed '+self.vlan_num+','+self.vlan_number
        
        self.vr_names = self.wan_switch4
        if len(self.vr_names) > 0:
            self.vrs = createSpecificVRInfo(self.vr_names)
        time.sleep(10)
    
        self.vrs[0]['vr_sess'].flush()
        self.vrs[0]['vr_sess'].execute("config t\n")
        self.vrs[0]['vr_sess'].execute("interface %s\n" % self.switch1_interf)
        self.vrs[0]['vr_sess'].execute("%s\n" % self.add_vlan)
        self.vrs[0]['vr_sess'].execute("no shut\n")
        #self.vrs[0]['vr_sess'].execute("no shut\n")
        self.vrs[0]['vr_sess'].close()

    
    def config_Aruba8325_Fiber_Lan_vlan2200(self):       
        self.step.genStep(" Config vlan 2200 in switch ")
        self.vr_names = self.lan_switch4
        if len(self.vr_names) > 0:
            self.vrs = createSpecificVRInfo(self.vr_names)
        time.sleep(10)
        
        self.vrs[0]['vr_sess'].flush()
        self.vrs[0]['vr_sess'].execute("config t\n")
        self.vrs[0]['vr_sess'].execute("vlan 2200\n")
        self.vrs[0]['vr_sess'].execute("no shut\n")
        self.vrs[0]['vr_sess'].execute("interface vlan2200\n")
        self.step.genInfo((("ip address %s 255.255.255.0\n")) % self.switch_vlan_ip)
        self.vrs[0]['vr_sess'].execute((("ip address %s 255.255.255.0\n")) % self.switch_vlan_ip)
        self.vrs[0]['vr_sess'].execute("no shutdown\n")
        self.vrs[0]['vr_sess'].execute("no shut\n")
        self.vrs[0]['vr_sess'].close()

    
    def add_Aruba8325_Fiber_Lan_vlan2200(self,x):       
        self.step.genStep(" Add vlan 2200 in switch ")        
        for key in list(self.Aruba8325_Fiber_Lan_vlan_dic1.keys()):
            if key == x:
                self.switch1_interf = self.Aruba8325_Fiber_Lan_vlan_dic1[key][0]
                self.vlan_num = self.Aruba8325_Fiber_Lan_vlan_dic1[key][1]
                self.step.genInfo("The current interface = %s" % x)
                self.step.genInfo(" vlan number = %s" % self.vlan_num)        
                self.add_vlan = 'vlan trunk allowed '+self.vlan_num+','+self.vlan_number
        
        self.vr_names = self.lan_switch4
        if len(self.vr_names) > 0:
            self.vrs = createSpecificVRInfo(self.vr_names)
        time.sleep(10)
    
        self.vrs[0]['vr_sess'].flush()
        self.vrs[0]['vr_sess'].execute("config t\n")
        self.vrs[0]['vr_sess'].execute("interface %s\n" % self.switch1_interf)
        self.vrs[0]['vr_sess'].execute("%s\n" % self.add_vlan)
        self.vrs[0]['vr_sess'].execute("no shutdown\n")
        #self.vrs[0]['vr_sess'].execute("no shut\n")
        self.vrs[0]['vr_sess'].close()
    

    def config_Aruba8325_Fiber_Wan_vlan(self,x):
        #self.step.genStep(" Config vlan 2200 in switch ")
        self.vr_names = self.wan_switch4
        if len(self.vr_names) > 0:
            self.vrs = createSpecificVRInfo(self.vr_names)
        time.sleep(10)
    
        #find the l3switch interface and vlan config on
        for key in list(self.Aruba8325_Fiber_Wan_vlan_dic1.keys()):
            if key == x:
                self.switch1_interf = self.Aruba8325_Fiber_Wan_vlan_dic1[key][0]
                self.vlan_num = self.Aruba8325_Fiber_Wan_vlan_dic1[key][1]
                self.step.genInfo("The current interface = %s" % x)
                self.step.genInfo(" vlan number = %s" % self.vlan_num)
            
        self.vrs[0]['vr_sess'].flush()
        self.vrs[0]['vr_sess'].execute("config t\n")
        self.vrs[0]['vr_sess'].execute("interface %s\n" % self.switch1_interf)
        self.vrs[0]['vr_sess'].execute("no vlan trunk native\n")
        self.vrs[0]['vr_sess'].execute("vlan trunk allowed %s\n" % self.vlan_num)
        self.vrs[0]['vr_sess'].execute("no shut\n")
        self.vrs[0]['vr_sess'].close()    
        return self.vlan_num


    def config_Aruba8325_Fiber_Lan_vlan(self,x):
        #self.step.genStep(" Config vlan 2200 in switch ")
        self.vr_names = self.lan_switch4
        if len(self.vr_names) > 0:
            self.vrs = createSpecificVRInfo(self.vr_names)
        time.sleep(10)
    
        #find the l3switch interface and vlan config on
        for key in list(self.Aruba8325_Fiber_Lan_vlan_dic1.keys()):
            if key == x:
                self.switch1_interf = self.Aruba8325_Fiber_Lan_vlan_dic1[key][0]
                self.vlan_num = self.Aruba8325_Fiber_Lan_vlan_dic1[key][1]
                self.step.genInfo("The current interface = %s" % x)
                self.step.genInfo("vlan number = %s" % self.vlan_num)
            
        self.vrs[0]['vr_sess'].flush()
        self.vrs[0]['vr_sess'].execute("config t\n")
        self.vrs[0]['vr_sess'].execute("interface %s\n" % self.switch1_interf)
        self.vrs[0]['vr_sess'].execute("no vlan trunk native\n")
        self.vrs[0]['vr_sess'].execute("vlan trunk allowed %s\n" % self.vlan_num)
        self.vrs[0]['vr_sess'].execute("no shut\n")
        self.vrs[0]['vr_sess'].close()    
        return self.vlan_num


    def recover_Aruba8325_Fiber_Lan_config(self,x):
        self.vr_names = self.lan_switch4
        if len(self.vr_names) > 0:
            self.vrs = createSpecificVRInfo(self.vr_names)
        time.sleep(10)
    
        #find the l3switch interface and vlan config on
        for key in list(self.Aruba8325_Fiber_Lan_vlan_config_dic1.keys()):
            if key == x:
                self.switch1_interf = self.Aruba8325_Fiber_Lan_vlan_config_dic1[key][0]
                self.configLines = self.Aruba8325_Fiber_Lan_vlan_config_dic1[key][1::]
                self.lastline = self.Aruba8325_Fiber_Lan_vlan_config_dic1[key][-1]
                self.step.genInfo("The current interface = %s" % x)
                self.step.genInfo("Config Lines = %s" % self.configLines)
                self.step.genInfo("Last Line = %s" % self.lastline)
                
                self.m1 = re.search('vlan trunk allowed (.*)', self.lastline)
                if self.m1 != None:
                    self.lastline_1 = self.m1.group(1).replace(" ", ",")
                    self.step.genInfo(self.lastline_1)
                    self.lastline_2 = 'vlan trunk allowed '+self.lastline_1
                    self.step.genInfo(self.lastline_2)
                    self.lastline_del_vlan2200 = 'vlan trunk allowed '+self.lastline_1+','+self.vlan_number
        self.vrs[0]['vr_sess'].flush()
        self.vrs[0]['vr_sess'].execute("config t\n")
        self.vrs[0]['vr_sess'].execute("interface %s\n" % self.switch1_interf)
        self.vrs[0]['vr_sess'].execute("no %s\n" % self.lastline_del_vlan2200)
        self.vrs[0]['vr_sess'].execute("no routing\n")
        for y in self.configLines:
            self.vrs[0]['vr_sess'].execute("%s\n" % y)
        self.vrs[0]['vr_sess'].execute("%s\n" % self.lastline_2)    
        self.vrs[0]['vr_sess'].execute("no shutdown\n")    
        self.vrs[0]['vr_sess'].close()    
           
        
        
        
    def recover_Aruba8325_Fiber_Wan_config(self,x):
        self.vr_names = self.wan_switch4
        if len(self.vr_names) > 0:
            self.vrs = createSpecificVRInfo(self.vr_names)
        time.sleep(10)
    
        #find the l3switch interface and vlan config on
        for key in list(self.Aruba8325_Fiber_Wan_vlan_config_dic1.keys()):
            if key == x:
                self.switch1_interf = self.Aruba8325_Fiber_Wan_vlan_config_dic1[key][0]
                self.configLines = self.Aruba8325_Fiber_Wan_vlan_config_dic1[key][1::]
                self.lastline = self.Aruba8325_Fiber_Wan_vlan_config_dic1[key][-1]
                self.step.genInfo("The current interface = %s" % x)
                self.step.genInfo("Config Lines = %s" % self.configLines)
                self.step.genInfo("Last Line = %s" % self.lastline)
                
                self.m1 = re.search('vlan trunk allowed (.*)', self.lastline)
                if self.m1 != None:
                    self.lastline_1 = self.m1.group(1).replace(" ", ",")
                    self.step.genInfo(self.lastline_1)
                    self.lastline_2 = 'vlan trunk allowed '+self.lastline_1
                    self.step.genInfo(self.lastline_2)                
                    self.lastline_del_vlan2200 = 'vlan trunk allowed '+self.lastline_1+','+self.vlan_number
        self.vrs[0]['vr_sess'].flush()
        #self.vrs[0]['vr_sess'].execute("enable t\n")
        self.vrs[0]['vr_sess'].execute("config t\n")
        self.vrs[0]['vr_sess'].execute("\n")
        self.vrs[0]['vr_sess'].execute("\n")
        self.vrs[0]['vr_sess'].execute("interface %s\n" % self.switch1_interf)
        self.vrs[0]['vr_sess'].execute("no %s\n" % self.lastline_del_vlan2200)
        self.vrs[0]['vr_sess'].execute("no routing\n")
        for y in self.configLines:
            self.vrs[0]['vr_sess'].execute("%s\n" % y)
        self.vrs[0]['vr_sess'].execute("%s\n" % self.lastline_2)    
        self.vrs[0]['vr_sess'].execute("no shutdown\n")    
        self.vrs[0]['vr_sess'].close()              
     
    


    def config_twan_nexus_vlan2200(self):
        
        self.step.genStep(" Config vlan 2200 in switch ")
        self.vr_names = self.wan_switch1
        if len(self.vr_names) > 0:
            self.vrs = createSpecificVRInfo(self.vr_names)
        time.sleep(10)
    
        self.vrs[0]['vr_sess'].flush()
        self.vrs[0]['vr_sess'].execute("config t\n")
        self.vrs[0]['vr_sess'].execute("vlan 2200\n")
        self.vrs[0]['vr_sess'].execute("state active\n")
    
        self.vrs[0]['vr_sess'].execute("interface vlan2200\n")
        self.switch_vlan_ip_mask = self.switch_vlan_ip+'/24'
        self.vrs[0]['vr_sess'].execute("ip address %s \n" % self.switch_vlan_ip_mask)
        self.vrs[0]['vr_sess'].execute("no shut\n")
        self.vrs[0]['vr_sess'].execute("no shut\n")
        self.vrs[0]['vr_sess'].execute("no shut\n")
        self.vrs[0]['vr_sess'].close()
 

    def config_tlan_arista_vlan_interface_general(self,x):
        self.step.genStep(" Config appliance link bonding interface with vlan. ")
        for key in list(self.switch2_tlan_appliance.keys()):
            if key == x:
                self.switch1_interf = self.switch2_tlan_appliance[key]
        self.step.genStep(" Following Appliance and Switch1. ")
        self.step.genInfo(" Appliance interface = %s " % x)
        self.step.genInfo(" Switch1 interface = %s " % self.switch1_interf)    

       
        for a1 in range(2):
            self.vr_names = self.lan_switch1
            if len(self.vr_names) > 0:
                self.vrs = createSpecificVRInfo_1(self.vr_names)   
            time.sleep(10)  

            self.vrs[0]['vr_sess'].execute("enable\n")
            self.step.genInfo("enable")
        
            self.vrs[0]['vr_sess'].execute("config t\n")
            self.step.genInfo("interface %s\n" % self.switch1_interf)
            self.vrs[0]['vr_sess'].execute("interface %s\n" % self.switch1_interf)
            
            self.step.genInfo("no switchport trunk native vlan\n")
            self.vrs[0]['vr_sess'].execute("no switchport trunk native vlan\n")
            self.vrs[0]['vr_sess'].execute("no switchport trunk native vlan\n")
            
            self.step.genInfo("no switchport\n")
            self.vrs[0]['vr_sess'].execute("no switchport\n")
            self.vrs[0]['vr_sess'].execute("no switchport\n")
            
            
            
            self.step.genInfo("%s \n" % self.tlan_arista_vlan_portchannel810_int_general_0)
            self.vrs[0]['vr_sess'].execute("%s \n" % self.tlan_arista_vlan_portchannel810_int_general_0)
            self.step.genInfo("%s \n" % self.tlan_arista_vlan_portchannel810_int_general_1)
            self.vrs[0]['vr_sess'].execute("%s \n" % self.tlan_arista_vlan_portchannel810_int_general_1)
            self.step.genInfo("%s \n" % self.tlan_arista_vlan_portchannel810_int_general_2)
            self.vrs[0]['vr_sess'].execute("%s \n" % self.tlan_arista_vlan_portchannel810_int_general_2) 
            self.step.genInfo("%s \n" % self.tlan_arista_vlan_portchannel810_int_general_3)
            self.vrs[0]['vr_sess'].execute("%s \n" % self.tlan_arista_vlan_portchannel810_int_general_3)   
            self.step.genInfo("%s \n" % self.tlan_arista_vlan_portchannel810_int_general_4)
            self.vrs[0]['vr_sess'].execute("%s \n" % self.tlan_arista_vlan_portchannel810_int_general_4) 
            self.vrs[0]['vr_sess'].close()




        
    def config_twan_nexus_vlan_interface_general(self,x):
        self.step.genStep(" Config appliance link bonding interface with vlan. ")
        for key in list(self.switch1_twan_appliance.keys()):
            if key == x:
                self.switch1_interf = self.switch1_twan_appliance[key]
        self.step.genStep(" Following Appliance and Switch1. ")
        self.step.genInfo(" Appliance interface = %s " % x)
        self.step.genInfo(" Switch1 interface = %s " % self.switch1_interf)    


        for a1 in range(2):
            self.vr_names = self.wan_switch1
            if len(self.vr_names) > 0:
                self.vrs = createSpecificVRInfo(self.vr_names)   
            time.sleep(10)                    
            self.vrs[0]['vr_sess'].execute("config t\n")
            self.step.genInfo("interface %s\n" % self.switch1_interf)
            self.vrs[0]['vr_sess'].execute("interface %s" % self.switch1_interf)
            self.step.genInfo("%s \n" % self.twan_nexus_vlan_portchannel3070_int_general_0)
        
            #self.vrs[0]['vr_sess'].execute("no %s\n" % self.twan_nexus_vlan_portchannel3070_int_general_4)
            #self.step.genInfo("no %s\n" % self.twan_nexus_vlan_portchannel3070_int_general_4)
        
        
            self.vrs[0]['vr_sess'].execute("no switchport\n")
            self.step.genInfo("no switchport \n")        
        
            self.vrs[0]['vr_sess'].execute("%s \n" % self.twan_nexus_vlan_portchannel3070_int_general_0)
            self.step.genInfo("%s \n" % self.twan_nexus_vlan_portchannel3070_int_general_1)
            self.vrs[0]['vr_sess'].execute("%s \n" % self.twan_nexus_vlan_portchannel3070_int_general_1)
            self.step.genInfo("%s \n" % self.twan_nexus_vlan_portchannel3070_int_general_2)
            self.vrs[0]['vr_sess'].execute("%s \n" % self.twan_nexus_vlan_portchannel3070_int_general_2)
            self.step.genInfo("%s \n" % self.twan_nexus_vlan_portchannel3070_int_general_3)
            self.vrs[0]['vr_sess'].execute("%s \n" % self.twan_nexus_vlan_portchannel3070_int_general_3)
            self.step.genInfo("%s \n" % self.twan_nexus_vlan_portchannel3070_int_general_4)
            self.vrs[0]['vr_sess'].execute("%s \n" % self.twan_nexus_vlan_portchannel3070_int_general_4)
            self.step.genInfo("%s \n" % self.twan_nexus_vlan_portchannel3070_int_general_5)
            self.vrs[0]['vr_sess'].execute("%s \n" % self.twan_nexus_vlan_portchannel3070_int_general_5)
            #self.step.genInfo("%s \n" % self.twan_nexus_vlan_portchannel3070_int_general_6)
            #self.vrs[0]['vr_sess'].execute("%s \n" % self.twan_nexus_vlan_portchannel3070_int_general_6)
            self.vrs[0]['vr_sess'].close()
    


    def config_lan_cisco3850_5_vlan_interface_portchannel(self, x):
    
        for a1 in range(1):
            self.vr_names = self.lan_switch3
            if len(self.vr_names) > 0:
                self.vrs = createSpecificVRInfo(self.vr_names)   
            time.sleep(10)                
            self.vrs[0]['vr_sess'].flush()
            self.vrs[0]['vr_sess'].execute("config t\n")
            self.step.genInfo("interface %s\n" % x)
            self.vrs[0]['vr_sess'].execute("interface %s\n" % x)
            self.vrs[0]['vr_sess'].execute("interface %s\n" % x)
            
            self.step.genInfo("no switchport\n")
            self.vrs[0]['vr_sess'].execute("no switchport\n")
            self.vrs[0]['vr_sess'].execute("no switchport\n")
            
            for b1 in self.self.cisco3850_5_VLAN_portchannel1:
                self.step.genInfo("%s\n" % b1)
                self.vrs[0]['vr_sess'].execute("%s\n" % b1)
                self.vrs[0]['vr_sess'].execute("%s\n" % b1)
            
            self.step.genInfo("no shut\n")
            self.vrs[0]['vr_sess'].execute("no shut\n" )
            self.vrs[0]['vr_sess'].execute("no shut\n" )
            self.vrs[0]['vr_sess'].close()        

    

    def config_tlan_arista_vlan_interface_portchannel810(self):
    
        for a1 in range(1):
            self.vr_names = self.lan_switch1
            if len(self.vr_names) > 0:
                self.vrs = createSpecificVRInfo_1(self.vr_names)   
            time.sleep(10)                
            self.vrs[0]['vr_sess'].flush()
            self.vrs[0]['vr_sess'].execute("config t\n")
            self.step.genInfo("interface %s\n" % self.arista_portchannel810_0)
            self.vrs[0]['vr_sess'].execute("interface %s\n" % self.arista_portchannel810_0)
            self.vrs[0]['vr_sess'].execute("interface %s\n" % self.arista_portchannel810_0)
            
            self.step.genInfo("no switchport trunk native vlan\n")
            self.vrs[0]['vr_sess'].execute("no switchport trunk native vlan\n")
            self.vrs[0]['vr_sess'].execute("no switchport trunk native vlan\n")
            
            
            self.step.genInfo("no switchport\n")
            self.vrs[0]['vr_sess'].execute("no switchport\n")
            self.vrs[0]['vr_sess'].execute("no switchport\n")
            
            
            self.step.genInfo("switchport\n")
            self.vrs[0]['vr_sess'].execute("switchport\n")
            self.vrs[0]['vr_sess'].execute("switchport\n")
            
            self.step.genInfo("%s\n" % self.tlan_arista_vlan_portchannel810_1)
            self.vrs[0]['vr_sess'].execute("%s\n" % self.tlan_arista_vlan_portchannel810_1)
            self.vrs[0]['vr_sess'].execute("%s\n" % self.tlan_arista_vlan_portchannel810_1) 
            #self.step.genInfo("%s\n" % self.tlan_arista_vlan_portchannel810_2)   
            #self.vrs[0]['vr_sess'].execute("%s\n" % self.tlan_arista_vlan_portchannel810_2)
            #self.vrs[0]['vr_sess'].execute("%s\n" % self.tlan_arista_vlan_portchannel810_2)
            self.step.genInfo("%s\n" % self.tlan_arista_vlan_portchannel810_3)
            self.vrs[0]['vr_sess'].execute("%s\n" % self.tlan_arista_vlan_portchannel810_3)
            self.vrs[0]['vr_sess'].execute("%s\n" % self.tlan_arista_vlan_portchannel810_3)
            self.step.genInfo("%s\n" % self.tlan_arista_vlan_portchannel810_4)
            self.vrs[0]['vr_sess'].execute("%s\n" % self.tlan_arista_vlan_portchannel810_4)
            self.vrs[0]['vr_sess'].execute("%s\n" % self.tlan_arista_vlan_portchannel810_4)
            self.step.genInfo("no shut\n")
            self.vrs[0]['vr_sess'].execute("no shut\n" )
            self.vrs[0]['vr_sess'].execute("no shut\n" )
            self.vrs[0]['vr_sess'].close()        






           
    def config_twan_nexus_vlan_interface_portchannel3070(self):
        self.step.genStep(" Config nexus port-channel 3070 VLAN")
        for a1 in range(1):
            self.vr_names = self.wan_switch1
            if len(self.vr_names) > 0:
                self.vrs = createSpecificVRInfo(self.vr_names)   
            time.sleep(10)                
            self.vrs[0]['vr_sess'].flush()
            self.vrs[0]['vr_sess'].execute("config t\n")
            
            self.step.genInfo(" nexus_port_channel_name = %s" % self.nexus_port_channel_name[0])
            self.step.genInfo("interface %s\n" % self.nexus_port_channel_name[0])
            self.vrs[0]['vr_sess'].execute("interface %s\n" % self.nexus_port_channel_name[0])
            self.vrs[0]['vr_sess'].execute("interface %s\n" % self.nexus_port_channel_name[0])
            
            self.step.genInfo("no switchport\n")
            self.vrs[0]['vr_sess'].execute("no switchport\n")
            
            self.step.genInfo("switchport\n")
            self.vrs[0]['vr_sess'].execute("switchport\n")
            
            
            self.step.genInfo("%s" % self.twan_nexus_vlan_portchannel3070_1)
            self.step.genInfo("%s\n" % self.twan_nexus_vlan_portchannel3070_1)
            self.vrs[0]['vr_sess'].execute("%s\n" % self.twan_nexus_vlan_portchannel3070_1)
            self.vrs[0]['vr_sess'].execute("%s\n" % self.twan_nexus_vlan_portchannel3070_1) 
            
            
            self.step.genInfo("%s" % self.twan_nexus_vlan_portchannel3070_2)
            self.step.genInfo("%s\n" % self.twan_nexus_vlan_portchannel3070_2)   
            self.vrs[0]['vr_sess'].execute("%s\n" % self.twan_nexus_vlan_portchannel3070_2)
            self.vrs[0]['vr_sess'].execute("%s\n" % self.twan_nexus_vlan_portchannel3070_2)
            
            self.step.genInfo("%s" % self.twan_nexus_vlan_portchannel3070_3)
            self.step.genInfo("%s\n" % self.twan_nexus_vlan_portchannel3070_3)
            self.vrs[0]['vr_sess'].execute("%s\n" % self.twan_nexus_vlan_portchannel3070_3)
            self.vrs[0]['vr_sess'].execute("%s\n" % self.twan_nexus_vlan_portchannel3070_3)
            
            
            self.step.genInfo("%s" % self.twan_nexus_vlan_portchannel3070_4)
            self.step.genInfo("%s\n" % self.twan_nexus_vlan_portchannel3070_4)
            self.vrs[0]['vr_sess'].execute("%s\n" % self.twan_nexus_vlan_portchannel3070_4)
            self.vrs[0]['vr_sess'].execute("%s\n" % self.twan_nexus_vlan_portchannel3070_4)
            
            
            #self.step.genInfo(" twan_nexus_vlan_portchannel3070_5 = %s" % self.twan_nexus_vlan_portchannel3070_5)
            #self.step.genInfo("%s\n" % self.twan_nexus_vlan_portchannel3070_5)
            #self.vrs[0]['vr_sess'].execute("%s\n" % self.twan_nexus_vlan_portchannel3070_5)
            #self.vrs[0]['vr_sess'].execute("%s\n" % self.twan_nexus_vlan_portchannel3070_5)            
            
            
            #self.step.genInfo(" twan_nexus_vlan_portchannel3070_6 = %s" % self.twan_nexus_vlan_portchannel3070_6)
            #self.step.genInfo("%s\n" % self.twan_nexus_vlan_portchannel3070_6)
            #self.vrs[0]['vr_sess'].execute("%s\n" % self.twan_nexus_vlan_portchannel3070_6)
            #self.vrs[0]['vr_sess'].execute("%s\n" % self.twan_nexus_vlan_portchannel3070_6)            
            
            
            
            self.step.genInfo("no shut\n")
            self.vrs[0]['vr_sess'].execute("no shut\n" )
            self.vrs[0]['vr_sess'].execute("no shut\n" )
            self.vrs[0]['vr_sess'].close()        
    


    def delete_single_tg_static_route_arista(self, ipa_tlanA):
        for b1 in range(2):
            self.vr_names = self.lan_switch1
            if len(self.vr_names) > 0:
                self.vrs = createSpecificVRInfo_1(self.vr_names)   
            time.sleep(10)                
            self.vrs[0]['vr_sess'].flush()
            self.vrs[0]['vr_sess'].execute("enable \n")
            self.vrs[0]['vr_sess'].execute("config t\n")        
        
            self.step.genInfo("no ip route %s %s\n" % (self.tg1_ipa_24, ipa_tlanA))
            self.vrs[0]['vr_sess'].execute("no ip route %s %s\n" % (self.tg1_ipa_24, ipa_tlanA))         
            self.vrs[0]['vr_sess'].execute("no ip route %s %s\n" % (self.tg1_ipa_24, ipa_tlanA))
            self.vrs[0]['vr_sess'].execute("no ip route %s %s\n" % (self.tg1_ipa_24, ipa_tlanA))
            self.vrs[0]['vr_sess'].close()                





    def tg_arista_native_vlan(self):
         
        self.vr_names = self.lan_switch1
        if len(self.vr_names) > 0:
            self.vrs = createSpecificVRInfo_1(self.vr_names)  
                    
        time.sleep(10)                
        self.vrs[0]['vr_sess'].flush()
        self.vrs[0]['vr_sess'].execute("enable \n")
        self.vrs[0]['vr_sess'].execute("config t\n")        
        self.vrs[0]['vr_sess'].execute("interface %s\n" % self.arista_tg_native_vlan[0])
        self.vrs[0]['vr_sess'].execute("interface %s\n" % self.arista_tg_native_vlan[0])
        self.step.genInfo("%s \n" % self.arista_tg_native_vlan[3])
        self.vrs[0]['vr_sess'].execute("%s \n" % self.arista_tg_native_vlan[3])  
        self.vrs[0]['vr_sess'].execute("%s \n" % self.arista_tg_native_vlan[3]) 
            
        self.step.genInfo("%s \n" % self.arista_tg_native_vlan[4])
        self.vrs[0]['vr_sess'].execute("%s \n" % self.arista_tg_native_vlan[4])  
        self.vrs[0]['vr_sess'].execute("%s \n" % self.arista_tg_native_vlan[4])              
        self.vrs[0]['vr_sess'].close()                
        

    def delete_tg_route_in_nexus(self):
        for y1 in self.onlytwan:
            rtra, ipa, nha = self.get_rtr_ip_nexthop(y1) 
            self.vr_names = self.wan_switch1
            if len(self.vr_names) > 0:
                self.vrs = createSpecificVRInfo(self.vr_names)   
            time.sleep(10)                
            self.vrs[0]['vr_sess'].flush()
            self.vrs[0]['vr_sess'].execute("config t\n")  

            self.step.genInfo("no ip route %s %s\n" % (self.tg2_ipa_24, ipa))
            self.vrs[0]['vr_sess'].execute("no ip route %s %s\n" % (self.tg2_ipa_24, ipa)) 
            self.vrs[0]['vr_sess'].execute("no ip route %s %s\n" % (self.tg2_ipa_24, ipa))
            self.vrs[0]['vr_sess'].execute("no ip route %s %s\n" % (self.tg2_ipa_24, ipa))
            self.vrs[0]['vr_sess'].close()


    def delete_tg_roue_in_arista(self):
        for y2 in self.onlytlan:
            rtra, ipa, nha = self.get_rtr_ip_nexthop(y2) 
            self.vr_names = self.lan_switch1
            if len(self.vr_names) > 0:
                self.vrs = createSpecificVRInfo_1(self.vr_names)   
            time.sleep(10)                
            self.vrs[0]['vr_sess'].flush()
            self.vrs[0]['vr_sess'].execute("enable \n")
            self.vrs[0]['vr_sess'].execute("config t\n")        
        
            self.step.genInfo("no ip route %s %s\n" % (self.tg1_ipa_24, ipa))
            self.vrs[0]['vr_sess'].execute("no ip route %s %s\n" % (self.tg1_ipa_24, ipa))         
            self.vrs[0]['vr_sess'].execute("no ip route %s %s\n" % (self.tg1_ipa_24, ipa))
            self.vrs[0]['vr_sess'].execute("no ip route %s %s\n" % (self.tg1_ipa_24, ipa))
            self.vrs[0]['vr_sess'].close()            


    def cisco3850_4_no_ip_native_vlan(self, x):
        for key in list(self.cisco3850_4_native_vlan_Dic.keys()):
            if key == x:
                self.nativeVlan_num = self.cisco3850_4_native_vlan_Dic[key]            
        self.step.genInfo(" nativeVlan_num = %s" % self.nativeVlan_num)        
        
        for a1 in range(2):
            self.vr_names = self.wan_switch3
            if len(self.vr_names) > 0:
                self.vrs = createSpecificVRInfo_1(self.vr_names)   
            time.sleep(10)    
            self.vrs[0]['vr_sess'].flush() 
            self.vrs[0]['vr_sess'].execute("enable \n")
            self.vrs[0]['vr_sess'].execute("config t \n")  
            self.vrs[0]['vr_sess'].execute("interface vlan%s \n" % self.nativeVlan_num)
            self.vrs[0]['vr_sess'].execute("no ip address \n")
            self.vrs[0]['vr_sess'].execute("no ip address \n")
            self.vrs[0]['vr_sess'].close()
            time.sleep(5)              




    def cisco3850_5_no_ip_native_vlan(self, x):
        for key in list(self.cisco3850_5_native_vlan_Dic.keys()):
            if key == x:
                self.nativeVlan_num = self.cisco3850_5_native_vlan_Dic[key]            
        self.step.genInfo(" nativeVlan_num = %s" % self.nativeVlan_num)        
        
        for a1 in range(2):
            self.vr_names = self.lan_switch3
            if len(self.vr_names) > 0:
                self.vrs = createSpecificVRInfo_1(self.vr_names)   
            time.sleep(10)    
            self.vrs[0]['vr_sess'].flush() 
            self.vrs[0]['vr_sess'].execute("enable \n")
            self.vrs[0]['vr_sess'].execute("config t \n")  
            self.vrs[0]['vr_sess'].execute("interface vlan%s \n" % self.nativeVlan_num)
            self.vrs[0]['vr_sess'].execute("no ip address \n")
            self.vrs[0]['vr_sess'].execute("no ip address \n")
            self.vrs[0]['vr_sess'].close()
            time.sleep(5)              



    def arista_no_ip_native_vlan(self, x):
        for key in list(self.arista_native_vlan_Dic.keys()):
            if key == x:
                self.nativeVlan_num = self.arista_native_vlan_Dic[key]            
        self.step.genInfo(" nativeVlan_num = %s" % self.nativeVlan_num)        
        
        for a1 in range(2):
            self.vr_names = self.lan_switch1
            if len(self.vr_names) > 0:
                self.vrs = createSpecificVRInfo_1(self.vr_names)   
            time.sleep(10)    
            self.vrs[0]['vr_sess'].flush() 
            self.vrs[0]['vr_sess'].execute("enable \n")
            self.vrs[0]['vr_sess'].execute("config t \n")  
            self.vrs[0]['vr_sess'].execute("interface vlan%s \n" % self.nativeVlan_num)
            self.vrs[0]['vr_sess'].execute("no ip address \n")
            self.vrs[0]['vr_sess'].execute("no ip address \n")
            self.vrs[0]['vr_sess'].close()
            time.sleep(5)                          



    def cisco3850_5_no_ip_native_vlan(self, x):
        for key in list(self.cisco3850_5_native_vlan_Dic.keys()):
            if key == x:
                self.nativeVlan_num = self.cisco3850_5_native_vlan_Dic[key]            
        self.step.genInfo(" nativeVlan_num = %s" % self.nativeVlan_num)        
        
        for a1 in range(2):
            self.vr_names = self.lan_switch3
            if len(self.vr_names) > 0:
                self.vrs = createSpecificVRInfo_1(self.vr_names)   
            time.sleep(10)    
            self.vrs[0]['vr_sess'].flush() 
            self.vrs[0]['vr_sess'].execute("enable \n")
            self.vrs[0]['vr_sess'].execute("config t \n")  
            self.vrs[0]['vr_sess'].execute("interface vlan%s \n" % self.nativeVlan_num)
            self.vrs[0]['vr_sess'].execute("no ip address \n")
            self.vrs[0]['vr_sess'].execute("no ip address \n")
            self.vrs[0]['vr_sess'].close()
            time.sleep(5)         




    def arista_config_ip_native_vlan(self, x):
        for key in list(self.arista_ip_Dic.keys()):
            if key == x:
                self.nativeVlan_ip = self.arista_ip_Dic[key]
        self.step.genInfo(" nativeVlan_ip = %s" % self.nativeVlan_ip)  
        self.nativeVlan_ip_24 = self.nativeVlan_ip+'/24'
        self.step.genInfo(" nativeVlan_ip_24 = %s" % self.nativeVlan_ip_24)        
        
        for key in list(self.arista_native_vlan_Dic.keys()):
            if key == x:
                self.nativeVlan_num = self.arista_native_vlan_Dic[key]            
        self.step.genInfo(" inside arista_config_ip_native_vlan - nativeVlan_num = %s" % self.nativeVlan_num)        
        
        for a1 in range(2):
            self.vr_names = self.lan_switch1
            if len(self.vr_names) > 0:
                self.vrs = createSpecificVRInfo_1(self.vr_names)   
            time.sleep(10)    
            self.vrs[0]['vr_sess'].flush() 
            #self.vrs[0]['vr_sess'].execute("enable \n")
            self.vrs[0]['vr_sess'].execute("config t \n")  
            self.vrs[0]['vr_sess'].execute("interface vlan%s \n" % self.nativeVlan_num)
            self.vrs[0]['vr_sess'].execute("ip address %s \n" % self.nativeVlan_ip_24)
            self.vrs[0]['vr_sess'].execute("ip address %s \n" % self.nativeVlan_ip_24)
            self.vrs[0]['vr_sess'].close()
            time.sleep(5)                        


    def cisco3850_4_config_ip_native_vlan(self, x):
        self.step.genInfo(self.cisco3850_4_ip_Dic)
        for key in list(self.cisco3850_4_ip_Dic.keys()):
            if key == x:
                self.nativeVlan_ip = self.cisco3850_4_ip_Dic[key]
        self.step.genInfo(" nativeVlan_ip = %s" % self.nativeVlan_ip)  
        self.step.genInfo(self.cisco3850_4_native_vlan_Dic)       
        for key in list(self.cisco3850_4_native_vlan_Dic.keys()):
            if key == x:
                self.nativeVlan_num = self.cisco3850_4_native_vlan_Dic[key]            
        self.step.genInfo(" inside cisco3850_4_config_ip_native_vlan - nativeVlan_num = %s" % self.nativeVlan_num)        
        
        for a1 in range(2):
            self.vr_names = self.wan_switch3
            if len(self.vr_names) > 0:
                self.vrs = createSpecificVRInfo_1(self.vr_names)   
            time.sleep(10)    
            self.vrs[0]['vr_sess'].flush() 
            #self.vrs[0]['vr_sess'].execute("enable \n")
            self.step.genInfo("config t \n")
            self.vrs[0]['vr_sess'].execute("config t \n")  
            self.step.genInfo("interface vlan%s \n" % self.nativeVlan_num)
            self.vrs[0]['vr_sess'].execute("interface vlan%s \n" % self.nativeVlan_num)
            self.step.genInfo((("ip address %s 255.255.255.0\n")) % self.nativeVlan_ip)
            self.vrs[0]['vr_sess'].execute((("ip address %s 255.255.255.0\n")) % self.nativeVlan_ip)
            self.vrs[0]['vr_sess'].execute((("ip address %s 255.255.255.0\n")) % self.nativeVlan_ip)
            self.vrs[0]['vr_sess'].close()
            time.sleep(5)  

            

    def cisco3850_5_config_ip_native_vlan(self, x):
        self.step.genInfo(self.cisco3850_5_ip_Dic)
        for key in list(self.cisco3850_5_ip_Dic.keys()):
            if key == x:
                self.nativeVlan_ip = self.cisco3850_5_ip_Dic[key]
        self.step.genInfo(" nativeVlan_ip = %s" % self.nativeVlan_ip)  
        self.step.genInfo(self.cisco3850_5_native_vlan_Dic)       
        for key in list(self.cisco3850_5_native_vlan_Dic.keys()):
            if key == x:
                self.nativeVlan_num = self.cisco3850_5_native_vlan_Dic[key]            
        self.step.genInfo(" inside cisco3850_5_config_ip_native_vlan - nativeVlan_num = %s" % self.nativeVlan_num)        
        
        for a1 in range(2):
            self.vr_names = self.lan_switch3
            if len(self.vr_names) > 0:
                self.vrs = createSpecificVRInfo_1(self.vr_names)   
            time.sleep(10)    
            self.vrs[0]['vr_sess'].flush() 
            #self.vrs[0]['vr_sess'].execute("enable \n")
            self.step.genInfo("config t \n")
            self.vrs[0]['vr_sess'].execute("config t \n")  
            self.step.genInfo("interface vlan%s \n" % self.nativeVlan_num)
            self.vrs[0]['vr_sess'].execute("interface vlan%s \n" % self.nativeVlan_num)
            self.step.genInfo((("ip address %s 255.255.255.0\n")) % self.nativeVlan_ip)
            self.vrs[0]['vr_sess'].execute((("ip address %s 255.255.255.0\n")) % self.nativeVlan_ip)
            self.vrs[0]['vr_sess'].execute((("ip address %s 255.255.255.0\n")) % self.nativeVlan_ip)
            self.vrs[0]['vr_sess'].close()
            time.sleep(5)                        



    def nexus_no_ip_native_vlan(self, x):
        #for key in self.nexus_ip_Dic.keys():
        #    if key == x:
        #        self.nativeVlan_ip = self.nexus_ip_Dic[key]
        #self.step.genInfo(" nativeVlan_ip = %s" % self.nativeVlan_ip)        
        
        for key in list(self.nexus_native_vlan_Dic.keys()):
            if key == x:
                self.nativeVlan_num = self.nexus_native_vlan_Dic[key]            
        self.step.genInfo(" nativeVlan_num = %s" % self.nativeVlan_num)        
        
        for a1 in range(2):
            self.vr_names = self.wan_switch1
            if len(self.vr_names) > 0:
                self.vrs = createSpecificVRInfo(self.vr_names)   
            time.sleep(10)    
            self.vrs[0]['vr_sess'].flush() 
            
            self.vrs[0]['vr_sess'].execute("config t \n")  
            self.vrs[0]['vr_sess'].execute("interface vlan%s \n" % self.nativeVlan_num)
            self.vrs[0]['vr_sess'].execute("no ip address \n")
            self.vrs[0]['vr_sess'].execute("no ip address \n")
            self.vrs[0]['vr_sess'].close()
            time.sleep(5)                        



    def nexus_config_ip_native_vlan(self, x):
        for key in list(self.nexus_ip_Dic.keys()):
            if key == x:
                self.nativeVlan_ip = self.nexus_ip_Dic[key]
        self.step.genInfo(" nativeVlan_ip = %s" % self.nativeVlan_ip)  
        self.nativeVlan_ip_24 = self.nativeVlan_ip+'/24'
        self.step.genInfo(" nativeVlan_ip_24 = %s" % self.nativeVlan_ip_24)        
        
        for key in list(self.nexus_native_vlan_Dic.keys()):
            if key == x:
                self.nativeVlan_num = self.nexus_native_vlan_Dic[key]            
        self.step.genInfo(" nativeVlan_num = %s" % self.nativeVlan_num)        
        
        for a1 in range(2):
            self.vr_names = self.wan_switch1
            if len(self.vr_names) > 0:
                self.vrs = createSpecificVRInfo(self.vr_names)   
            time.sleep(10)    
            self.vrs[0]['vr_sess'].flush() 
            
            self.vrs[0]['vr_sess'].execute("config t \n")  
            self.vrs[0]['vr_sess'].execute("interface vlan%s \n" % self.nativeVlan_num)
            self.vrs[0]['vr_sess'].execute("ip address %s \n" % self.nativeVlan_ip_24)
            self.vrs[0]['vr_sess'].execute("ip address %s \n" % self.nativeVlan_ip_24)
            self.vrs[0]['vr_sess'].close()
            time.sleep(5)                        


    #def no_system_route_rtrTry(self):
    #    for key in self.rtrDic2.keys():
    #        self.step.genInfo("no system router %s" % self.rtrDic2[key][0])
    #        self.spsessions[0].execute("no system router %s" % self.rtrDic2[key][0])


    def no_system_route_rtr(self):
        for key in list(self.rtrDic2.keys()):
            self.step.genInfo("no system router %s" % self.rtrDic2[key][0])
            self.spsessions[0].execute("no system router %s" % self.rtrDic2[key][0])            

    def delete_arista_static_route_to_nexus(self, destInterf, sourceInterf):
        rtra, ipa, nha = self.get_rtr_ip_nexthop(destInterf) 
        rtraS, ipaS, nhaS = self.get_rtr_ip_nexthop(sourceInterf) 
        self.m1 = re.search(r'\d+\.\d+\.\d+', ipa)
        if self.m1 != None:  
            self.dstip = self.m1.group()
            self.dstip_24 = self.dstip+'.0/24'
            self.step.genInfo("dstip_24 = %s" % self.dstip_24)
            
        self.step.genInfo("no ip route %s %s \n" % (self.dstip_24, ipaS))
        for a1 in range(2):
            self.vr_names_tlan0 = self.lan_switch1
            if len(self.vr_names_tlan0) > 0:
                self.vrs_tlan0 = createSpecificVRInfo_1(self.vr_names_tlan0)   
            time.sleep(15)  
                
            self.vrs_tlan0[0]['vr_sess'].flush() 
            self.vrs_tlan0[0]['vr_sess'].execute("enable \n")
            self.vrs_tlan0[0]['vr_sess'].execute("config t \n")  
           
            self.vrs_tlan0[0]['vr_sess'].execute("no ip route %s %s \n" % (self.dstip_24, ipaS))
            self.vrs_tlan0[0]['vr_sess'].execute("no ip route %s %s \n" % (self.dstip_24, ipaS))
            self.vrs_tlan0[0]['vr_sess'].close()
            time.sleep(5)
        



    def delete_nexus_static_route_to_arista(self, destInterf, sourceInterf):
        rtra, ipa, nha = self.get_rtr_ip_nexthop(destInterf) 
        rtraS, ipaS, nhaS = self.get_rtr_ip_nexthop(sourceInterf) 
        self.m1 = re.search(r'\d+\.\d+\.\d+', ipa)
        if self.m1 != None:  
            self.dstip = self.m1.group()
            self.dstip_24 = self.dstip+'.0/24'
            self.step.genInfo("dstip_24 = %s" % self.dstip_24)
            
        self.step.genInfo("no ip route %s %s \n" % (self.dstip_24, ipaS))
        for a1 in range(2):
            self.vr_names = self.wan_switch1
            if len(self.vr_names) > 0:
                self.vrs = createSpecificVRInfo(self.vr_names)   
            time.sleep(10)    
            self.vrs[0]['vr_sess'].flush() 
            self.vrs[0]['vr_sess'].execute("enable \n")
            self.vrs[0]['vr_sess'].execute("config t \n")  
        
            self.vrs[0]['vr_sess'].execute("no ip route %s %s \n" % (self.dstip_24, ipaS))
            self.vrs[0]['vr_sess'].execute("no ip route %s %s \n" % (self.dstip_24, ipaS))
            self.vrs[0]['vr_sess'].close()
            time.sleep(5)





    def add_arista_static_route_to_nexus_1(self, destInterf, sourceInterf):
        self.step.genInfo(" Inside add_arista_static_route_to_nexus ")
        self.step.genInfo("destInterf = %s" % destInterf)
        self.step.genInfo("sourceInterf = %s" % sourceInterf)
        self.step.genInfo((("ip route %s 255.255.255.0 %s \n")) % (destInterf, sourceInterf))
        for a1 in range(2):
            self.vr_names_tlan0 = self.lan_switch1
            if len(self.vr_names_tlan0) > 0:
                self.vrs_tlan0 = createSpecificVRInfo_1(self.vr_names_tlan0)   
            time.sleep(15)  
                
            self.vrs_tlan0[0]['vr_sess'].flush() 
            self.vrs_tlan0[0]['vr_sess'].execute("enable \n")
            self.vrs_tlan0[0]['vr_sess'].execute("config t \n")  
           
            self.vrs_tlan0[0]['vr_sess'].execute((("ip route %s 255.255.255.0 %s \n")) % (destInterf, sourceInterf))
            self.vrs_tlan0[0]['vr_sess'].execute((("ip route %s 255.255.255.0 %s \n")) % (destInterf, sourceInterf))
            self.vrs_tlan0[0]['vr_sess'].execute((("ip route %s 255.255.255.0 %s \n")) % (destInterf, sourceInterf))
            self.vrs_tlan0[0]['vr_sess'].close()
            time.sleep(5)
        

    def add_arista_static_route_to_nexus(self, destInterf, sourceInterf):
        self.step.genInfo(" Inside add_arista_static_route_to_nexus ")
        self.step.genInfo("destInterf = %s" % destInterf)
        self.step.genInfo("sourceInterf = %s" % sourceInterf)
        self.step.genInfo("ip route %s %s \n" % (destInterf, sourceInterf))
        for a1 in range(2):
            self.vr_names_tlan0 = self.lan_switch1
            if len(self.vr_names_tlan0) > 0:
                self.vrs_tlan0 = createSpecificVRInfo_1(self.vr_names_tlan0)   
            time.sleep(15)  
                
            self.vrs_tlan0[0]['vr_sess'].flush() 
            self.vrs_tlan0[0]['vr_sess'].execute("enable \n")
            self.vrs_tlan0[0]['vr_sess'].execute("config t \n")  
           
            self.vrs_tlan0[0]['vr_sess'].execute("ip route %s %s \n" % (destInterf, sourceInterf))
            self.vrs_tlan0[0]['vr_sess'].execute("ip route %s %s \n" % (destInterf, sourceInterf))
            self.vrs_tlan0[0]['vr_sess'].execute("ip route %s %s \n" % (destInterf, sourceInterf))
            self.vrs_tlan0[0]['vr_sess'].close()
            time.sleep(5)

    def add_nexus_static_route_to_arista_1(self, destInterf, sourceInterf):
        self.step.genInfo("destInterf = %s" % destInterf)
        self.step.genInfo("sourceInterf = %s" % sourceInterf)
        self.step.genInfo((("ip route %s 255.255.255.0 %s \n")) % (destInterf, sourceInterf))
        for a1 in range(2):
            self.vr_names = self.wan_switch1
            if len(self.vr_names) > 0:
                self.vrs = createSpecificVRInfo(self.vr_names)   
            time.sleep(10)    
            self.vrs[0]['vr_sess'].flush() 
            self.vrs[0]['vr_sess'].execute("enable \n")
            self.vrs[0]['vr_sess'].execute("config t \n")  
        
            self.vrs[0]['vr_sess'].execute((("ip route %s 255.255.255.0 %s \n")) % (destInterf, sourceInterf))
            self.vrs[0]['vr_sess'].execute((("ip route %s 255.255.255.0 %s \n")) % (destInterf, sourceInterf))
            self.vrs[0]['vr_sess'].close()
            time.sleep(5)


    def add_nexus_static_route_to_arista(self, destInterf, sourceInterf):
        self.step.genInfo("destInterf = %s" % destInterf)
        self.step.genInfo("sourceInterf = %s" % sourceInterf)
        self.step.genInfo("ip route %s %s \n" % (destInterf, sourceInterf))
        for a1 in range(2):
            self.vr_names = self.wan_switch1
            if len(self.vr_names) > 0:
                self.vrs = createSpecificVRInfo(self.vr_names)   
            time.sleep(10)    
            self.vrs[0]['vr_sess'].flush() 
            self.vrs[0]['vr_sess'].execute("enable \n")
            self.vrs[0]['vr_sess'].execute("config t \n")  
        
            self.vrs[0]['vr_sess'].execute("ip route %s %s \n" % (destInterf, sourceInterf))
            self.vrs[0]['vr_sess'].execute("ip route %s %s \n" % (destInterf, sourceInterf))
            self.vrs[0]['vr_sess'].close()
            time.sleep(5)




    def build_appOriginDic1(self, d2, d1):
        d2.update({"%s" % d1[0]: d1})
        self.step.genInfo(d2) 
        return d2        

    def arista_tlan_admin_action(self, interf, action1):
        for key in list(self.switch2_tlan_appliance.keys()):
            if key == interf:
                self.theInterface = self.switch2_tlan_appliance[key]
                
        self.step.genInfo(" arista = %s" % self.switch2_tlan_appliance)       
        self.step.genInfo(" theInterface = %s" % self.theInterface)        
        #self.step.genInfo(" origin_allowed = %s" % origin_allowed)        
        
        self.vr_names_tlan0 = self.lan_switch1
        if len(self.vr_names_tlan0) > 0:
            self.vrs = createSpecificVRInfo_1(self.vr_names_tlan0)   
        time.sleep(10)      
        self.vrs[0]['vr_sess'].flush() 
        self.vrs[0]['vr_sess'].execute("\n")
        self.vrs[0]['vr_sess'].execute("enable\n")
        self.vrs[0]['vr_sess'].execute("config t\n") 
        self.step.genInfo(" interface %s\n" % self.theInterface)       
        self.vrs[0]['vr_sess'].execute("interface %s\n" % self.theInterface)
        self.step.genInfo(" %s\n" % action1)
        self.vrs[0]['vr_sess'].execute("%s\n" % action1)
        self.vrs[0]['vr_sess'].close()


    def Aruba8325_Fiber_Lan_admin_action(self, interf, action1):
        self.step.genInfo(" value in = %s" % interf)
        m1 = re.search('lag', interf)
        m2 = re.search('vlan', interf)
        m3 = re.search('lan', interf)
        if m1 == None and m2 == None and m3 != None:
            self.step.genInfo(" no lag ")
            for key in list(self.switch8_lan_appliance.keys()):
                if key == interf:
                    self.theInterface = self.switch8_lan_appliance[key]
                
            self.step.genInfo(" Aruba8325_Fiber_Lan = %s" % self.switch8_lan_appliance)       
            self.step.genInfo(" theInterface = %s" % self.theInterface)        
            #self.step.genInfo(" origin_allowed = %s" % origin_allowed)        
        else:
            self.theInterface = interf
            self.step.genInfo(" else interf with lag= %s" % self.theInterface)
            
        self.vr_names_tlan0 = self.lan_switch4
        if len(self.vr_names_tlan0) > 0:
            self.vrs = createSpecificVRInfo(self.vr_names_tlan0)   
        time.sleep(10)      
        self.vrs[0]['vr_sess'].flush() 
        self.vrs[0]['vr_sess'].execute("\n")
        #self.vrs[0]['vr_sess'].execute("enable\n")
        rt1 = self.vrs[0]['vr_sess'].execute("config t\n") 
        self.step.genInfo(rt1)
        self.step.genInfo("interface %s\n" % self.theInterface)       
        rt1 = self.vrs[0]['vr_sess'].execute("interface %s\n" % self.theInterface)
        self.step.genInfo(rt1)
        #self.vrs[0]['vr_sess'].execute("interface %s\n" % self.theInterface)
        self.step.genInfo(" %s\n" % action1)
        rt1 = self.vrs[0]['vr_sess'].execute("%s\n" % action1)
        self.step.genInfo(rt1)
        #self.vrs[0]['vr_sess'].execute("%s\n" % action1)
        self.vrs[0]['vr_sess'].close()



    def Aruba8325_Fiber_Wan_admin_action(self, interf, action1):
        m1 = re.search('lag', interf)
        m2 = re.search('vlan', interf)
        m3 = re.search('wan', interf)
        if m1 == None and m2 == None and m3 != None:
            for key in list(self.switch7_wan_appliance.keys()):
                if key == interf:
                    self.theInterface = self.switch7_wan_appliance[key]
                
            self.step.genInfo(" Aruba8325_Fiber_Wan = %s" % self.switch7_wan_appliance)       
            self.step.genInfo(" theInterface = %s" % self.theInterface)        
            #self.step.genInfo(" origin_allowed = %s" % origin_allowed)        
        else:
            self.theInterface = interf
            self.step.genInfo(" else interf with lag= %s" % self.theInterface)
            
        self.vr_names_tlan0 = self.wan_switch4
        if len(self.vr_names_tlan0) > 0:
            self.vrs = createSpecificVRInfo(self.vr_names_tlan0)   
        time.sleep(10)      
        self.vrs[0]['vr_sess'].flush() 
        self.vrs[0]['vr_sess'].execute("\n")
        #self.vrs[0]['vr_sess'].execute("enable\n")
        self.vrs[0]['vr_sess'].execute("config t\n") 
        self.step.genInfo(" interface %s\n" % self.theInterface)       
        self.vrs[0]['vr_sess'].execute("interface %s\n" % self.theInterface)
        self.step.genInfo(" %s\n" % action1)
        self.vrs[0]['vr_sess'].execute("%s\n" % action1)
        self.vrs[0]['vr_sess'].close()



    def arista_portchannel_admin_action(self, portc, action1):
        '''
        for key in self.switch2_tlan_appliance.keys():
            if key == interf:
                self.theInterface = self.switch2_tlan_appliance[key]
                
        self.step.genInfo(" arista = %s" % self.switch2_tlan_appliance)       
        self.step.genInfo(" theInterface = %s" % self.theInterface)        
        #self.step.genInfo(" origin_allowed = %s" % origin_allowed)        
        '''
        for a1 in range(2):
            self.vr_names_tlan0 = self.lan_switch1
            if len(self.vr_names_tlan0) > 0:
                self.vrs = createSpecificVRInfo_1(self.vr_names_tlan0)  
 
            time.sleep(10)                
            self.vrs[0]['vr_sess'].flush() 
            self.vrs[0]['vr_sess'].execute("\n")
            self.vrs[0]['vr_sess'].execute("enable\n")
            self.vrs[0]['vr_sess'].execute("config t\n") 
            time.sleep(2)        
            self.vrs[0]['vr_sess'].execute("interface %s\n" % portc)
            time.sleep(2)
            self.vrs[0]['vr_sess'].execute("%s\n" % action1)
            self.vrs[0]['vr_sess'].close()    
        




    def config_twan_origin(self, x):
        self.step.genInfo("config_twan_origin interface = %s" % x)
        for key in list(self.all_appOriginDic1.keys()):
            if key == x:
                self.twanorigin = self.all_appOriginDic1[key]
        self.step.genInfo(" *** === *** ")
        self.step.genInfo("twanorigin = %s" % self.twanorigin)

        '''
        if self.twan0OriginV[0] == x:
            self.twanorigin = self.twan0OriginV
        elif self.twan1OriginV[0] == x:
            self.twanorigin = self.twan1OriginV
        '''
        
        for key in list(self.switch1_twan_appliance.keys()):
            if key == x:
                self.switch1_interf = self.switch1_twan_appliance[key]
        self.step.genStep(" Following Appliance and Switch1. ")
        self.step.genInfo(" Appliance interface = %s " % x)
        self.step.genInfo(" Switch1 interface = %s " % self.switch1_interf)     

        for a1 in range(2):
            self.vr_names = self.wan_switch1
            if len(self.vr_names) > 0:
                self.vrs = createSpecificVRInfo(self.vr_names)   
            time.sleep(10)                
            self.vrs[0]['vr_sess'].flush()
            self.vrs[0]['vr_sess'].execute("config t\n")
            self.step.genInfo("interface %s\n" % self.switch1_interf)
            self.vrs[0]['vr_sess'].execute("interface %s\n" % self.switch1_interf)
            
            self.step.genInfo("no %s\n" % self.twan_nexus_portchannel3070_ALL[-1])
            self.vrs[0]['vr_sess'].execute("no %s\n" % self.twan_nexus_portchannel3070_ALL[-1])
            self.step.genInfo("no %s\n" % self.twan_nexus_portchannel3070_ALL[-1])
            self.vrs[0]['vr_sess'].execute("no %s\n" % self.twan_nexus_portchannel3070_ALL[-1])
            
            self.step.genInfo("no switchport\n")
            self.vrs[0]['vr_sess'].execute("no switchport\n")
            time.sleep(3)
            
            self.step.genInfo("switchport\n")
            self.vrs[0]['vr_sess'].execute("switchport\n")
            time.sleep(3)
            
            self.step.genInfo("switchport mode trunk\n")
            self.vrs[0]['vr_sess'].execute("switchport mode trunk\n")
            time.sleep(3)
            
            self.step.genInfo("%s\n" % self.twanorigin[3])
            self.vrs[0]['vr_sess'].execute("%s\n" % self.twanorigin[3])
            self.step.genInfo("%s\n" % self.twanorigin[3])
            self.vrs[0]['vr_sess'].execute("%s\n" % self.twanorigin[3])
            time.sleep(3)
            
            self.step.genInfo("%s\n" % self.twanorigin[4])
            self.vrs[0]['vr_sess'].execute("%s\n" % self.twanorigin[4])
            self.vrs[0]['vr_sess'].execute("%s\n" % self.twanorigin[4])
            time.sleep(3)
            
            self.step.genInfo("%s\n" % self.twanorigin[5])
            self.vrs[0]['vr_sess'].execute("%s\n" % self.twanorigin[5])
            self.vrs[0]['vr_sess'].execute("%s\n" % self.twanorigin[5])
            time.sleep(3)
            
            self.step.genInfo("no shutdown\n")
            self.vrs[0]['vr_sess'].execute("no shutdown\n")
            #self.vrs[0]['vr_sess'].execute("switchport trunk allowed vlan 810,3070\n")        
            #self.vrs[0]['vr_sess'].execute("no speed 25000\n")
            self.vrs[0]['vr_sess'].close()        
        
        
        
        
        


    def config_tlan_origin(self, interf): 
        self.step.genInfo("config_tlan_origin interface = %s" % interf)
        for key in list(self.all_appOriginDic1.keys()):
            if key == interf:
                self.tlanorigin = self.all_appOriginDic1[key]
        self.step.genInfo(" *** === ***")        
        self.step.genInfo("tlanorigin = %s" % self.tlanorigin)
        '''
        if self.tlan0OriginV[0] == interf:
            self.tlanorigin = self.tlan0OriginV
        elif self.tlan1OriginV[0] == interf:
            self.tlanorigin = self.tlan1OriginV
        '''    
            
        for key in list(self.switch2_tlan_appliance.keys()):
            if key == interf:
                self.theInterface = self.switch2_tlan_appliance[key]
                
        self.step.genInfo(" arista = %s" % self.switch2_tlan_appliance)       
        self.step.genInfo(" theInterface = %s" % self.theInterface)        
        #self.step.genInfo(" origin_allowed = %s" % origin_allowed)        
        
        for a1 in range(2):
            self.vr_names_tlan0 = self.lan_switch1
            if len(self.vr_names_tlan0) > 0:
                self.vrs_tlan0 = createSpecificVRInfo_1(self.vr_names_tlan0)   
            time.sleep(15)  
            
            self.vrs_tlan0[0]['vr_sess'].flush() 
            self.r1 = self.vrs_tlan0[0]['vr_sess'].execute("enable \n")        
            self.step.genInfo("r1 = %s" % self.r1)
            time.sleep(2)
            self.r1 = self.vrs_tlan0[0]['vr_sess'].execute("config t \n")
            time.sleep(2)
            self.step.genInfo("interface %s" % self.theInterface)
            self.r1 = self.vrs_tlan0[0]['vr_sess'].execute("interface %s\n" % self.theInterface)
            self.step.genInfo("interface %s" % self.theInterface)
            self.r1 = self.vrs_tlan0[0]['vr_sess'].execute("interface %s\n" % self.theInterface)
            time.sleep(3)
            
            self.step.genInfo("no channel-group 810 \n")
            self.r1 = self.vrs_tlan0[0]['vr_sess'].execute("no channel-group 810\n")
            self.r1 = self.vrs_tlan0[0]['vr_sess'].execute("no channel-group 810\n")
            time.sleep(3)
            
            self.step.genInfo("no switchport \n")
            self.r1 = self.vrs_tlan0[0]['vr_sess'].execute("no switchport\n")
            self.r1 = self.vrs_tlan0[0]['vr_sess'].execute("no switchport\n")
            time.sleep(3)
            
            self.step.genInfo("no switchport trunk native vlan \n")
            self.r1 = self.vrs_tlan0[0]['vr_sess'].execute("no switchport trunk native vlan\n")
            self.r1 = self.vrs_tlan0[0]['vr_sess'].execute("no switchport trunk native vlan\n")
            time.sleep(3)
            
            self.step.genInfo("%s\n" % self.tlanorigin[0])
            self.r1 = self.vrs_tlan0[0]['vr_sess'].execute("%s\n" % self.tlanorigin[0])
            self.r1 = self.vrs_tlan0[0]['vr_sess'].execute("%s\n" % self.tlanorigin[0])
            time.sleep(3)
            
            self.step.genInfo("%s\n" % self.tlanorigin[1])
            self.r1 = self.vrs_tlan0[0]['vr_sess'].execute("%s\n" % self.tlanorigin[1])
            self.r1 = self.vrs_tlan0[0]['vr_sess'].execute("%s\n" % self.tlanorigin[1]) 
            time.sleep(3)
            
            self.step.genInfo("%s\n" % self.tlanorigin[2])
            self.r1 = self.vrs_tlan0[0]['vr_sess'].execute("%s\n" % self.tlanorigin[2])
            self.r1 = self.vrs_tlan0[0]['vr_sess'].execute("%s\n" % self.tlanorigin[2]) 
            time.sleep(3)
            
            #self.step.genInfo("no %s\n" % self.tlan_arista_portchannel810_ALL[-1])
            #self.vrs_tlan0[0]['vr_sess'].execute("no %s\n" % self.tlan_arista_portchannel810_ALL[-1])
            #self.step.genInfo("no %s\n" % self.tlan_arista_portchannel810_ALL[-1])
            #self.vrs_tlan0[0]['vr_sess'].execute("no %s\n" % self.tlan_arista_portchannel810_ALL[-1])        
            
            self.step.genInfo("%s\n" % self.tlanorigin[3])
            self.r1 = self.vrs_tlan0[0]['vr_sess'].execute("%s \n" % self.tlanorigin[3] )
            self.step.genInfo("%s\n" % self.tlanorigin[3])
            self.r1 = self.vrs_tlan0[0]['vr_sess'].execute("%s \n" % self.tlanorigin[3] )
            time.sleep(3)
            
            self.step.genInfo("%s" % self.tlanorigin[4])
            self.r1 = self.vrs_tlan0[0]['vr_sess'].execute("%s \n" % self.tlanorigin[4])
            self.step.genInfo("%s" % self.tlanorigin[4])
            self.r1 = self.vrs_tlan0[0]['vr_sess'].execute("%s \n" % self.tlanorigin[4])
            time.sleep(3)
            
            self.step.genInfo("%s" % self.tlanorigin[5])
            self.r1 = self.vrs_tlan0[0]['vr_sess'].execute("%s \n" % self.tlanorigin[5])
            self.step.genInfo("%s" % self.tlanorigin[5])
            self.r1 = self.vrs_tlan0[0]['vr_sess'].execute("%s \n" % self.tlanorigin[5])
            time.sleep(3)
            
            self.step.genInfo("no shutdown\n")
            self.r1 = self.vrs_tlan0[0]['vr_sess'].execute("no shutdown \n")
            self.step.genInfo("no shutdown \n")
            self.r1 = self.vrs_tlan0[0]['vr_sess'].execute("no shutdown \n")
            
            self.vrs_tlan0[0]['vr_sess'].close()
            time.sleep(5)    




    

    def config_tlan_arista_PortChannel_810(self, interf):
        for key in list(self.switch2_tlan_appliance.keys()):
            if key == interf:
                self.theInterface = self.switch2_tlan_appliance[key]
                
        self.step.genInfo(" arista = %s" % self.switch2_tlan_appliance)       
        self.step.genInfo(" theInterface = %s" % self.theInterface)        
        #self.step.genInfo(" origin_allowed = %s" % origin_allowed)        
        
        for a1 in range(2):
            self.vr_names_tlan0 = self.lan_switch1
            if len(self.vr_names_tlan0) > 0:
                self.vrs_tlan0 = createSpecificVRInfo_1(self.vr_names_tlan0)   
            time.sleep(15)  
            
            self.vrs_tlan0[0]['vr_sess'].flush() 
            self.r1 = self.vrs_tlan0[0]['vr_sess'].execute("enable \n")        
            self.step.genInfo("r1 = %s" % self.r1)
            self.r1 = self.vrs_tlan0[0]['vr_sess'].execute("config t \n")
            self.step.genInfo("r1 = %s" % self.r1)
            self.r1 = self.vrs_tlan0[0]['vr_sess'].execute("interface %s\n" % self.theInterface)
            self.step.genInfo("r1 = %s" % self.r1)
            self.r1 = self.vrs_tlan0[0]['vr_sess'].execute("interface %s\n" % self.theInterface)
            self.step.genInfo("r1 = %s" % self.r1)
            self.r1 = self.vrs_tlan0[0]['vr_sess'].execute("%s \n" % self.tlan_arista_portchannel810_0 )
            self.step.genInfo("r1 = %s" % self.r1)
            self.r1 = self.vrs_tlan0[0]['vr_sess'].execute("%s \n" % self.tlan_arista_portchannel810_0 )
            self.step.genInfo("r1 = %s" % self.r1)
            self.r1 = self.vrs_tlan0[0]['vr_sess'].execute("%s \n" % self.tlan_arista_portchannel810_allow)
            self.step.genInfo("r1 = %s" % self.r1)
            self.r1 = self.vrs_tlan0[0]['vr_sess'].execute("%s \n" % self.tlan_arista_portchannel810_allow)
            self.step.genInfo("r1 = %s" % self.r1)
            self.r1 = self.vrs_tlan0[0]['vr_sess'].execute("%s \n" % self.tlan_arista_portchannel810_3)
            self.step.genInfo("r1 = %s" % self.r1)
            self.r1 = self.vrs_tlan0[0]['vr_sess'].execute("%s \n" % self.tlan_arista_portchannel810_3)
            self.step.genInfo("r1 = %s" % self.r1)
            
            self.vrs_tlan0[0]['vr_sess'].close()
            time.sleep(5)    
    
    
    def delete_tlan_arista_PortChannel_810(self, interf):
        pass
        '''
        self.step.genInfo(" delete_tlan_arista_PortChannel_810 = %s" % interf)
        for key in self.switch2_tlan_appliance.keys():
            if key == interf:
                self.theInterface = self.switch2_tlan_appliance[key]
                
        self.step.genInfo(" arista = %s" % self.switch2_tlan_appliance)       
        self.step.genInfo(" theInterface = %s" % self.theInterface)        
        #self.step.genInfo(" origin_allowed = %s" % origin_allowed)        
        
        for a1 in range(2):
            self.vr_names_tlan0 = self.lan_switch1
            if len(self.vr_names_tlan0) > 0:
                self.vrs_tlan0 = createSpecificVRInfo_1(self.vr_names_tlan0)   
            time.sleep(15)  
            
            self.vrs_tlan0[0]['vr_sess'].flush() 
            self.r1 = self.vrs_tlan0[0]['vr_sess'].execute("enable \n")        
            self.step.genInfo("config t\n")
            self.r1 = self.vrs_tlan0[0]['vr_sess'].execute("config t \n")
            self.step.genInfo("%s\n" % self.theInterface)
            self.r1 = self.vrs_tlan0[0]['vr_sess'].execute("interface %s\n" % self.theInterface)
            self.step.genInfo("%s\n" % self.theInterface)
            self.r1 = self.vrs_tlan0[0]['vr_sess'].execute("interface %s\n" % self.theInterface)
            self.step.genInfo("%s\n" % self.tlan_arista_portchannel810_3)
            self.r1 = self.vrs_tlan0[0]['vr_sess'].execute("no %s \n" % self.tlan_arista_portchannel810_3)
            self.step.genInfo("%s\n" % self.tlan_arista_portchannel810_0)
            self.r1 = self.vrs_tlan0[0]['vr_sess'].execute("no %s \n" % self.tlan_arista_portchannel810_0 )
            self.step.genInfo("%s\n" % self.tlan_arista_portchannel810_allow)
            self.r1 = self.vrs_tlan0[0]['vr_sess'].execute("no %s \n" % self.tlan_arista_portchannel810_allow)
            self.step.genInfo("r1 = %s" % self.r1)
            
            self.vrs_tlan0[0]['vr_sess'].close()
            time.sleep(5)        
        '''




        
    def WebUI_linkBonding_config(self, x, y):
        self.step.genInfo("inside x = %s" % x)
        self.flag1 = 0
        self.mr = applianceGetBySp(RestURL.LINK_BONDING, self.sps[0])
        self.step.genInfo(json.dumps(self.mr,indent=4))
        
        for key in list(self.mr.keys()):
            if key == y:
                self.v1 = self.mr[key]
                self.step.genInfo(json.dumps(self.v1,indent=4))
                for key in list(self.v1.keys()):
                    if key == "portlist":
                        self.v2 = self.v1[key]
                        #self.step.genInfo(self.v2)
                        if self.v2 == x: 
                            self.flag1 = 1
                            
        if self.flag1 == 1:
            self.step.genInfo(" Link Bonding config correctly, check WebUI.")    
        else:
            raise AssertionError(" WebUI, link bonding Not config correctly.")        
        




  
    def WebUI_linkBondig_status(self, y):
        for aa1 in range(30):
            try:
                intout = applianceGetBySp(RestURL.NETWORK_INTERFACES, self.sps[0])
                self.step.genInfo(json.dumps(intout,indent=4))
            except requests.exceptions.HTTPError as e:
                self.step.genInfo(str(e))
                time.sleep(5)
            if len(intout) == 0:
                time.sleep(5)
                self.step.genInfo(" ** aa1 = %s" % aa1)
                pass
            else:
                break

        for key in list(intout.keys()):
            if key == "ifInfo":
                self.v1 = intout[key]
        for a1 in self.v1:
            for key in list(a1.keys()):
                if key == "ifname":
                    if a1[key] == y:
                        self.index1 = self.v1.index(a1)
                        self.step.genInfo("index = %s" % self.index1)
                        self.v10 = self.v1[self.index1]
                        break                        
        return self.v10
        

    def get_linkBonding_status(self, x):
        for a in range(20):
            self.out1 = self.spsessions[0].execute("show interf %s brief" % x)
            self.step.genInfo(self.out1)
            self.m100 = re.search('Admin up:\s+(\w+)', self.out1)
            self.m200 = re.search('Link up:\s+(\w+)', self.out1)
            if self.m100 != None and self.m200 != None:
                self.step.genInfo(self.m100.group())
                self.step.genInfo(self.m100.group(1))
                self.badmin = self.m100.group(1)
                self.step.genInfo(self.badmin)
                
                self.step.genInfo(self.m200.group())
                self.step.genInfo(self.m200.group(1))
                self.blink = self.m200.group(1)
                self.step.genInfo(self.blink) 
                break
            else:
                time.sleep(5)  
    
        return self.badmin, self.blink



        
        
    def restore_origin_nexus_ports(self, x):
        self.step.genInfo("x = %s" % x)
        self.step.genInfo("twan0_name = %s" % self.twan0_name)
        if x == self.twan0_name:
            self.step.genInfo(" here is twan0")
            self.config_twan0_origin(x)
        elif x == self.twan1_name:
            self.step.genInfo(" here is twan1")
            self.config_twan1_origin(x)


    def cisco3850_5_lan_admin_action(self, x, action1):
        self.m1 = re.search('port-channel', x)
        if self.m1 == None:
            for key in list(self.switch6_lan_appliance.keys()):
                if key == x:
                    self.switch1_interf = self.switch6_lan_appliance[key]
            self.step.genStep(" Following Appliance and Switch1. ")
            self.step.genInfo(" Appliance interface = %s " % x)
            self.step.genInfo(" Switch1 interface = %s " % self.switch1_interf)     
        else:
            self.switch1_interf = x


        for a in range(2):
            self.vr_names = self.lan_switch3
            if len(self.vr_names) > 0:
                self.vrs = createSpecificVRInfo(self.vr_names)   
            time.sleep(10)                
            self.vrs[0]['vr_sess'].flush() 
            self.vrs[0]['vr_sess'].execute("\n")
            self.vrs[0]['vr_sess'].execute("config t\n") 
            time.sleep(3)
            self.step.genInfo("interface %s\n" % self.switch1_interf)       
            self.vrs[0]['vr_sess'].execute("interface %s\n" % self.switch1_interf)
            self.vrs[0]['vr_sess'].execute("interface %s\n" % self.switch1_interf)
            time.sleep(3)
            self.step.genInfo("%s\n" % action1)
            self.vrs[0]['vr_sess'].execute("%s\n" % action1)
            self.vrs[0]['vr_sess'].execute("%s\n" % action1)
            self.vrs[0]['vr_sess'].execute("%s\n" % action1)
            self.vrs[0]['vr_sess'].close()





    def cisco3850_4_wan_admin_action(self, x, action1):
        
        for key in list(self.switch5_wan_appliance.keys()):
            if key == x:
                self.switch1_interf = self.switch5_wan_appliance[key]
        self.step.genStep(" Following Appliance and Switch1. ")
        self.step.genInfo(" Appliance interface = %s " % x)
        self.step.genInfo(" Switch1 interface = %s " % self.switch1_interf)     

        for b in range(2):
            self.vr_names = self.wan_switch3
            if len(self.vr_names) > 0:
                self.vrs = createSpecificVRInfo(self.vr_names)   
            time.sleep(10)                
            self.vrs[0]['vr_sess'].flush() 
            self.vrs[0]['vr_sess'].execute("\n")
            self.vrs[0]['vr_sess'].execute("config t\n") 
            self.vrs[0]['vr_sess'].execute("config t\n")            
            self.step.genInfo("interface %s\n" % self.switch1_interf)
            self.vrs[0]['vr_sess'].execute("interface %s\n" % self.switch1_interf)
            self.vrs[0]['vr_sess'].execute("interface %s\n" % self.switch1_interf)
            self.step.genInfo("%s\n" % action1)
            self.vrs[0]['vr_sess'].execute("%s\n" % action1)
            self.vrs[0]['vr_sess'].execute("%s\n" % action1)
            self.vrs[0]['vr_sess'].execute("%s\n" % action1)
            self.vrs[0]['vr_sess'].close()


            
   
    def nexus_twan_admin_action(self, x, action1):
        for key in list(self.switch1_twan_appliance.keys()):
            if key == x:
                self.switch1_interf = self.switch1_twan_appliance[key]
        self.step.genStep(" Following Appliance and Switch1. ")
        self.step.genInfo(" Appliance interface = %s " % x)
        self.step.genInfo(" Switch1 interface = %s " % self.switch1_interf)     

        self.vr_names = self.wan_switch1
        if len(self.vr_names) > 0:
            self.vrs = createSpecificVRInfo(self.vr_names)   
        time.sleep(10)                
        self.vrs[0]['vr_sess'].flush() 
        self.vrs[0]['vr_sess'].execute("\n")
        self.vrs[0]['vr_sess'].execute("config t\n")  
        self.vrs[0]['vr_sess'].execute("interface %s\n" % self.switch1_interf)
        self.vrs[0]['vr_sess'].execute("%s\n" % action1)
        self.vrs[0]['vr_sess'].close()


    def nexus_portchannel_admin_action(self, portc, action1):
        self.vr_names = self.wan_switch1
        if len(self.vr_names) > 0:
            self.vrs = createSpecificVRInfo(self.vr_names)   
        time.sleep(10)                
        self.vrs[0]['vr_sess'].flush() 
        self.vrs[0]['vr_sess'].execute("\n")
        self.vrs[0]['vr_sess'].execute("config t\n")  
        self.vrs[0]['vr_sess'].execute("interface %s\n" % portc)
        self.vrs[0]['vr_sess'].execute("%s\n" % action1)
        self.vrs[0]['vr_sess'].close()    
        

    def cisco3850_4_portchannel_admin_action(self, x, action1):
        #for key in self.switch5_wan_appliance.keys():
        #    if key == x:
        #        self.switch1_interf = self.switch5_wan_appliance[key]
        #self.step.genStep(" Following Appliance and Switch1. ")
        #self.step.genInfo(" Appliance interface = %s " % x)
        #self.step.genInfo(" Switch1 interface = %s " % self.switch1_interf)     

    
        self.vr_names = self.wan_switch3
        if len(self.vr_names) > 0:
            self.vrs = createSpecificVRInfo(self.vr_names)   
        time.sleep(10)                
        self.vrs[0]['vr_sess'].flush() 
        self.vrs[0]['vr_sess'].execute("\n")
        self.vrs[0]['vr_sess'].execute("config t\n") 
        self.step.genInfo("interface %s\n" % x)        
        self.vrs[0]['vr_sess'].execute("interface %s\n" % x)
        self.vrs[0]['vr_sess'].execute("interface %s\n" % x)
        time.sleep(5)
        self.step.genInfo("%s\n" % action1)
        self.vrs[0]['vr_sess'].execute("%s\n" % action1)
        self.vrs[0]['vr_sess'].execute("%s\n" % action1)
        self.vrs[0]['vr_sess'].execute("%s\n" % action1)
        self.vrs[0]['vr_sess'].close()  



    def cisco3850_5_portchannel_admin_action(self, x, action1):
        #for key in self.switch6_lan_appliance.keys():
        #    if key == x:
        #        self.switch1_interf = self.switch6_lan_appliance[key]
        #self.step.genStep(" Following Appliance and Switch1. ")
        #self.step.genInfo(" Appliance interface = %s " % x)
        #self.step.genInfo(" Switch1 interface = %s " % self.switch1_interf)     

    
        self.vr_names = self.lan_switch3
        if len(self.vr_names) > 0:
            self.vrs = createSpecificVRInfo(self.vr_names)   
        time.sleep(10)                
        self.vrs[0]['vr_sess'].flush() 
        self.vrs[0]['vr_sess'].execute("\n")
        self.vrs[0]['vr_sess'].execute("config t\n") 
        self.step.genInfo("interface %s\n" % x)        
        self.vrs[0]['vr_sess'].execute("interface %s\n" % x)
        self.vrs[0]['vr_sess'].execute("interface %s\n" % x)
        time.sleep(5)
        self.step.genInfo("%s\n" % action1)
        self.vrs[0]['vr_sess'].execute("%s\n" % action1)
        self.vrs[0]['vr_sess'].execute("%s\n" % action1)
        self.vrs[0]['vr_sess'].execute("%s\n" % action1)
        self.vrs[0]['vr_sess'].close()  




    def nexus_show_portchannel(self, pc):
        self.vr_names = self.wan_switch1
        if len(self.vr_names) > 0:
            self.vrs = createSpecificVRInfo(self.vr_names)   
        time.sleep(10)                
        self.vrs[0]['vr_sess'].flush() 
        self.out1 = self.vrs[0]['vr_sess'].execute("show port-channel database interface %s" % pc)  
        self.step.genInfo(json.dumps(self.out1, indent=4))        
        self.vrs[0]['vr_sess'].close()
        

    def all_rtr_there(self):
        for a1 in range(1,(int(self.rtr_number)+1)):
            self.out1 = self.spsessions[0].execute("internal query iterate subtree /cn/tunneld/system/config/router" )
            self.step.genInfo(self.out1)
            self.m1 = re.findall('rtr%s' % a1, self.out1)
            self.step.genInfo(" *** following is mmatch m1 ***")
            self.step.genInfo(self.m1)
            self.step.genInfo(" *** following is mmatch m1 end ***")        
            if len(self.m1) > 4: 
                self.len1 = len(self.m1)
                self.step.genInfo(" **** total length = %s ****" % self.len1)
                self.step.genInfo(self.len1)        
                self.step.genInfo(" rtr%s is found. " % a1)
            else:
                self.restore_all_deploy_rtr_1()     



    def get_twan_origin_config(self, x):
        self.step.genInfo(" Current interface = %s" % x)
       
        for key in list(self.switch1_twan_appliance.keys()):
            if key == x:
                self.switch1_interf = self.switch1_twan_appliance[key]
        self.step.genStep(" Following Appliance and Switch1. ")
        self.step.genInfo(" Appliance interface = %s " % x)
        self.step.genInfo(" Switch1 interface = %s " % self.switch1_interf)     

        self.vr_names = self.wan_switch1
        if len(self.vr_names) > 0:
            self.vrs = createSpecificVRInfo(self.vr_names)   
        time.sleep(10)                
        self.vrs[0]['vr_sess'].flush() 
        self.vrs[0]['vr_sess'].execute("\n")
        for a in range(1):
           self.out1 = self.vrs[0]['vr_sess'].execute("show run interface %s\n" % self.switch1_interf)
           self.out1 = self.vrs[0]['vr_sess'].execute("show run interface %s\n" % self.switch1_interf)
           self.out1 = self.vrs[0]['vr_sess'].execute("show run interface %s\n" % self.switch1_interf)
           self.step.genInfo("out1 = %s" % self.out1)
           self.step.genInfo("len of out1 = %s" % len(self.out1))
                  
        self.out2 = self.out1.split('\n')
        self.step.genInfo(self.out2)
        self.out2 = self.switchInfo2 = [b1.strip('\r') for b1 in self.out2]
        self.origin = []
        for c1 in self.out2:
            self.m3 = re.search('^\s+switchport|speed|no', c1)
            if self.m3 != None:
                self.origin.append(c1)
        self.step.genInfo("origin = %s" % self.origin)
        self.vrs[0]['vr_sess'].close()
        return self.origin    


    def delete_twan_nexus_PortChannel_3070(self, x):
        pass
        '''
        for key in self.switch1_twan_appliance.keys():
            if key == x:
                self.switch1_interf = self.switch1_twan_appliance[key]
        self.step.genStep(" Following Appliance and Switch1. ")
        self.step.genInfo(" Appliance interface = %s " % x)
        self.step.genInfo(" Switch1 interface = %s " % self.switch1_interf)     


        self.vr_names = self.wan_switch1
        if len(self.vr_names) > 0:
            self.vrs = createSpecificVRInfo(self.vr_names)   
        time.sleep(10)                
        self.vrs[0]['vr_sess'].flush()
        self.vrs[0]['vr_sess'].execute("config t\n")
        self.vrs[0]['vr_sess'].execute("inter %s\n" % self.switch1_interf)
        self.vrs[0]['vr_sess'].execute("no %s\n" % self.twan_nexus_portchannel3070[4])
        self.vrs[0]['vr_sess'].execute("no %s\n" % self.twan_nexus_portchannel3070[4])
        #self.vrs[0]['vr_sess'].execute("no channel-group 3070\n")
        #self.vrs[0]['vr_sess'].execute("no channel-group 3070\n")   
        self.vrs[0]['vr_sess'].execute("no %s\n" % self.twan_nexus_portchannel3070[3])
        self.vrs[0]['vr_sess'].execute("no %s\n" % self.twan_nexus_portchannel3070[3])        
        #self.vrs[0]['vr_sess'].execute("no speed 25000\n")
        #self.vrs[0]['vr_sess'].execute("no speed 25000\n")
        self.vrs[0]['vr_sess'].close()
        '''
        
    
    def config_twan0_origin(self, x): 
        for key in list(self.switch1_twan_appliance.keys()):
            if key == x:
                self.switch1_interf = self.switch1_twan_appliance[key]
        self.step.genStep(" Following Appliance and Switch1. ")
        self.step.genInfo(" Appliance interface = %s " % x)
        self.step.genInfo(" Switch1 interface = %s " % self.switch1_interf)  
    
        self.vr_names = self.wan_switch1
        if len(self.vr_names) > 0:
            self.vrs = createSpecificVRInfo(self.vr_names)   
        time.sleep(10)                
        self.vrs[0]['vr_sess'].flush()
        self.vrs[0]['vr_sess'].execute("config t\n")
        self.vrs[0]['vr_sess'].execute("interface %s\n" % self.wan_switch1)
        #self.vrs[0]['vr_sess'].execute("inter eth1/2\n")
        self.vrs[0]['vr_sess'].execute("%s\n" % self.twan0_origin_2)
        self.vrs[0]['vr_sess'].execute("%s\n" % self.twan0_origin_2)
        #self.vrs[0]['vr_sess'].execute("switchport trunk native vlan 3070\n")
        self.vrs[0]['vr_sess'].execute("%s\n" % self.twan0_origin_allow)
        self.vrs[0]['vr_sess'].execute("%s\n" % self.twan0_origin_allow)
        #self.vrs[0]['vr_sess'].execute("switchport trunk allowed vlan 810,3070\n")        
        #self.vrs[0]['vr_sess'].execute("no speed 25000\n")
        self.vrs[0]['vr_sess'].close()        



    def config_twan1_origin(self, x):
        self.step.genInfo(" Config twan1 origin ")
        for key in list(self.switch1_twan_appliance.keys()):
            if key == x:
                self.switch1_interf = self.switch1_twan_appliance[key]
        self.step.genStep(" Following Appliance and Switch1. ")
        self.step.genInfo(" Appliance interface = %s " % x)
        self.step.genInfo(" Switch1 interface = %s " % self.switch1_interf)  
        
        self.vr_names = self.wan_switch1
        if len(self.vr_names) > 0:
            self.vrs = createSpecificVRInfo(self.vr_names)   
        time.sleep(10)                
        self.vrs[0]['vr_sess'].flush()
        self.vrs[0]['vr_sess'].execute("config t\n")
        self.step.genInfo("interface %s\n" % self.switch1_interf)
        self.vrs[0]['vr_sess'].execute("interface %s\n" % self.switch1_interf)
        #self.vrs[0]['vr_sess'].execute("inter eth1/2\n")
        self.step.genInfo("%s\n" % self.twan1_origin_2)
        self.vrs[0]['vr_sess'].execute("%s\n" % self.twan1_origin_2)
        self.vrs[0]['vr_sess'].execute("%s\n" % self.twan1_origin_2)
        self.vrs[0]['vr_sess'].execute("%s\n" % self.twan1_origin_2)
        #self.vrs[0]['vr_sess'].execute("switchport trunk native vlan 800\n")
        self.step.genInfo("%s\n" % self.twan1_origin_allow)
        self.vrs[0]['vr_sess'].execute("%s\n" % self.twan1_origin_allow)
        self.vrs[0]['vr_sess'].execute("%s\n" % self.twan1_origin_allow)
        self.vrs[0]['vr_sess'].execute("%s\n" % self.twan1_origin_allow)
        #self.vrs[0]['vr_sess'].execute("switchport trunk allowed vlan 800,820\n")        
        #self.vrs[0]['vr_sess'].execute("no speed 25000\n")
        self.vrs[0]['vr_sess'].close()                
        


    def config_lan_cisco3850_5_PortChannel_1(self):
        
        #for key in self.switch6_lan_appliance.keys():
        #    if key == x:
        #        self.switch1_interf = self.switch6_lan_appliance[key]
        #self.step.genStep(" Following Appliance and Switch1. ")
        #self.step.genInfo(" Appliance interface = %s " % x)
        #self.step.genInfo(" Switch1 interface = %s " % self.switch1_interf)     


        self.vr_names = self.lan_switch3
        if len(self.vr_names) > 0:
            self.vrs = createSpecificVRInfo(self.vr_names)   
        time.sleep(10)                
        self.vrs[0]['vr_sess'].flush()
        self.vrs[0]['vr_sess'].execute("config t\n")
        self.step.genInfo("interface %s\n" % self.port_channel_name)
        self.vrs[0]['vr_sess'].execute("interface %s\n" % self.port_channel_name)
        
        self.step.genInfo("no switchport\n")
        self.vrs[0]['vr_sess'].execute("no switchport \n")
       
        for a in self.lan_cisco3850_5_portchannel1:
            self.step.genInfo("%s\n" % a) 
            self.vrs[0]['vr_sess'].execute("%s\n" % a)  
            time.sleep(3)            
            self.step.genInfo("no shut\n")
            self.vrs[0]['vr_sess'].execute("no shut\n")
        self.vrs[0]['vr_sess'].close()        





    def config_wan_cisco3850_4_PortChannel_1(self):
        
        #for key in self.switch5_wan_appliance.keys():
        #    if key == x:
        #        self.switch1_interf = self.switch5_wan_appliance[key]
        #self.step.genStep(" Following Appliance and Switch1. ")
        #self.step.genInfo(" Appliance interface = %s " % x)
        #self.step.genInfo(" Switch1 interface = %s " % self.switch1_interf)     


        self.vr_names = self.wan_switch3
        if len(self.vr_names) > 0:
            self.vrs = createSpecificVRInfo(self.vr_names)   
        time.sleep(10)                
        self.vrs[0]['vr_sess'].flush()
        self.vrs[0]['vr_sess'].execute("config t\n")
        self.step.genInfo("interface %s\n" % self.port_channel_name)
        self.vrs[0]['vr_sess'].execute("interface %s\n" % self.port_channel_name)
        
        self.step.genInfo("no switchport\n")
        self.vrs[0]['vr_sess'].execute("no switchport \n")
       
        for a in self.wan_cisco3850_4_portchannel1:
            self.step.genInfo("%s\n" % a) 
            self.vrs[0]['vr_sess'].execute("%s\n" % a)  
            time.sleep(3)            
            self.step.genInfo("no shut\n")
            self.vrs[0]['vr_sess'].execute("no shut\n")
        self.vrs[0]['vr_sess'].close()        




    def config_twan_nexus_PortChannel_3070(self, x):
        
        for key in list(self.switch1_twan_appliance.keys()):
            if key == x:
                self.switch1_interf = self.switch1_twan_appliance[key]
        self.step.genStep(" Following Appliance and Switch1. ")
        self.step.genInfo(" Appliance interface = %s " % x)
        self.step.genInfo(" Switch1 interface = %s " % self.switch1_interf)     


        self.vr_names = self.wan_switch1
        if len(self.vr_names) > 0:
            self.vrs = createSpecificVRInfo(self.vr_names)   
        time.sleep(10)                
        self.vrs[0]['vr_sess'].flush()
        self.vrs[0]['vr_sess'].execute("config t\n")
        self.step.genInfo("interface %s\n" % self.switch1_interf)
        self.vrs[0]['vr_sess'].execute("interface %s\n" % self.switch1_interf)
        #self.vrs[0]['vr_sess'].execute("inter eth1/2\n")
        #self.step.genInfo("no switchport\n")
        #self.vrs[0]['vr_sess'].execute("no switchport \n")
        #self.vrs[0]['vr_sess'].execute("inter eth1/2\n")
        
        self.step.genInfo("%s\n" % self.nexus_portchannel3070_1) 
        self.vrs[0]['vr_sess'].execute("%s\n" % self.nexus_portchannel3070_1)   
        
        self.step.genInfo("%s\n" % self.nexus_portchannel3070_2)
        self.vrs[0]['vr_sess'].execute("%s\n" % self.nexus_portchannel3070_2)
        
        self.step.genInfo("%s\n" % self.nexus_portchannel3070_3)
        self.vrs[0]['vr_sess'].execute("%s\n" % self.nexus_portchannel3070_3)
        
        self.step.genInfo("%s\n" % self.twan_nexus_portchannel3070_allow)
        self.vrs[0]['vr_sess'].execute("%s\n" % self.twan_nexus_portchannel3070_allow)
        
        self.step.genInfo("%s\n" % self.nexus_portchannel3070_0)
        self.vrs[0]['vr_sess'].execute("%s\n" % self.nexus_portchannel3070_0)
        
        
        self.step.genInfo("no shut\n")
        self.vrs[0]['vr_sess'].execute("no shut\n")
        self.vrs[0]['vr_sess'].close()        


        #####################################################

        self.vr_names = self.wan_switch1
        if len(self.vr_names) > 0:
            self.vrs = createSpecificVRInfo(self.vr_names)   
        time.sleep(10)                
        self.vrs[0]['vr_sess'].flush()
        self.vrs[0]['vr_sess'].execute("config t\n")
        self.vrs[0]['vr_sess'].execute("inter %s\n" % self.switch1_interf)
        #self.vrs[0]['vr_sess'].execute("switchport\n")
        #self.vrs[0]['vr_sess'].execute("switchport mode trunk\n")
        #self.vrs[0]['vr_sess'].execute("switchport trunk native vlan 3070\n")
        #self.vrs[0]['vr_sess'].execute("switchport trunk allowed vlan 810,3070\n")
        self.vrs[0]['vr_sess'].execute("%s\n" % self.twan_nexus_portchannel3070[3])
        self.vrs[0]['vr_sess'].execute("%s\n" % self.twan_nexus_portchannel3070[3])
        #self.vrs[0]['vr_sess'].execute("speed 25000\n")
        #self.vrs[0]['vr_sess'].execute("speed 25000\n")
        self.vrs[0]['vr_sess'].execute("%s\n" % self.twan_nexus_portchannel3070[4])
        self.vrs[0]['vr_sess'].execute("%s\n" % self.twan_nexus_portchannel3070[4])
        #self.vrs[0]['vr_sess'].execute("channel-group 3070\n")
        #self.vrs[0]['vr_sess'].execute("channel-group 3070\n")
        self.vrs[0]['vr_sess'].close()        




    def delete_linkBonding_rtr(self):
        for a1 in range(0,int(self.rtr_number)):
        #for a1 in range(1,2):
            self.out5 = self.spsessions[0].execute("internal query iterate subtree /cn/tunneld/system/config/router" )
            self.step.genInfo(self.out5)
            self.m5 = re.search('\/ifname\s+\=\s+bwan%s' % a1, self.out5)
            self.m6 = re.search('\/ifname\s+\=\s+blan%s' % a1, self.out5)
            if self.m5 != None or self.m6 != None:
                self.step.genInfo(" *** This is strange following is mmatch m1 ***")
                self.step.genInfo(self.m5.group())
                self.step.genInfo(" *** STRANGE following is mmatch m1 end ***")
                #self.len1 = len(self.m1)
                #self.step.genInfo(" **** total length = %s ****" % self.len1)
                #self.step.genInfo(self.len1)
                #self.spsessions[0].execute("config t")
                self.step.genInfo("internal set delete - /cn/tunneld/system/config/router/rtr%s" % a1)
                self.spsessions[0].execute("internal set delete - /cn/tunneld/system/config/router/rtr%s" % a1)
            else:
                self.step.genInfo(" not find RTR bwan or blan . ")
                
                
    def delete_linkBonding_config(self):
        for a1 in range(0,int(self.rtr_number)):
            self.out5 = self.spsessions[0].execute("internal q i - /net/interface/config" )
            self.step.genInfo(self.out5)             
            self.m7 = re.search('bwan%s' % a1, self.out5)
            self.m8 = re.search('blan%s' % a1, self.out5)
            if self.m7 != None or self.m8 != None:
                self.step.genInfo("internal set delete - /net/interface/config/bwan%s" % a1) 
                self.step.genInfo("internal set delete - /net/interface/config/blan%s" % a1)
                
                self.spsessions[0].execute("internal set delete - /net/interface/config/bwan%s" % a1) 
                self.spsessions[0].execute("internal set delete - /net/interface/config/blan%s" % a1)
            else:
                self.step.genInfo(" not find bwan or blan. ")
            


    def restore_all_deploy_rtr(self):
        self.step.genInfo(json.dumps(self.rtrDic2,indent=4))
        for key in list(self.rtrDic2.keys()):
           
            self.step.genInfo("key = %s" % key)
            self.v1 = self.rtrDic2[key]
            self.step.genInfo("v1 = %s" % self.v1)
            #self.step.genInfo("v1[0] = %s" % self.v1[0])
            self.m20 = re.search('wan', key)
            if self.m20 != None:
                self.step.genInfo(" config %s" % self.rtrDic2[key][0])
                self.spsessions[0].execute( "no system router %s " % self.rtrDic2[key][0]) 
                time.sleep(3)
                self.spsessions[0].execute(" system router %s create interface %s wan" % (self.rtrDic2[key][0], key))
                self.spsessions[0].execute(" system router %s ip %s /24 nexthop %s vlan 0" % (self.rtrDic2[key][0], self.v1[1], self.v1[2]))
                self.spsessions[0].execute(" system router %s ip %s outbound-max-bw 10000000" % (self.rtrDic2[key][0], self.v1[1]))      
                time.sleep(20)  
            else:
                self.step.genInfo(" config %s" % self.rtrDic2[key][0])
                self.spsessions[0].execute( "no system router %s " % self.v1[0]) 
                time.sleep(3)
                self.spsessions[0].execute(" system router %s create interface %s lan" % (self.rtrDic2[key][0], key))
                self.spsessions[0].execute(" system router %s ip %s /24 nexthop %s vlan 0" % (self.rtrDic2[key][0], self.v1[1], self.v1[2]))   
                time.sleep(20)                


    def restore_all_deploy_rtr_1(self):
        self.step.genInfo(json.dumps(self.rtrDic1_ipv4_ipv6,indent=4))
        for key in list(self.rtrDic1_ipv4_ipv6.keys()):
           
            self.step.genInfo("key = %s" % key)
            self.v1 = self.rtrDic1_ipv4_ipv6[key]
            self.step.genInfo("v1 = %s" % self.v1)
            #self.step.genInfo("v1[0] = %s" % self.v1[0])
            self.m20 = re.search('wan', key)
            if self.m20 != None:
                self.step.genInfo(" config %s" % self.rtrDic1_ipv4_ipv6[key][0])
                self.spsessions[0].execute( "no system router %s " % self.rtrDic1_ipv4_ipv6[key][0], timeout=300) 
                time.sleep(5)
                if key == "wan2":
                    #self.spsessions[0].execute("interface wan2 port-type SFP", timeout=300)
                    self.Config_Port_Type("wan2")
                    time.sleep(5)
                self.spsessions[0].execute(" system router %s create interface %s wan" % (self.rtrDic1_ipv4_ipv6[key][0], key), timeout=300)
                time.sleep(5)
                self.spsessions[0].execute(" system router %s ip %s /24 nexthop %s vlan 0" % (self.rtrDic1_ipv4_ipv6[key][0], self.v1[1], self.v1[2]), timeout=300)
                time.sleep(5)
                self.spsessions[0].execute(" system router %s ip %s outbound-max-bw 10000000" % (self.rtrDic1_ipv4_ipv6[key][0], self.v1[1]), timeout=300)                 
                time.sleep(20)  
                if self.rtrDic1_ipv4_ipv6[key][3] != "none":
                    self.spsessions[0].execute(" system router %s ip %s /120 nexthop %s vlan 0" % (self.rtrDic1_ipv4_ipv6[key][0], self.v1[3], self.v1[4]), timeout=300)
                    time.sleep(5)
                    self.spsessions[0].execute(" system router %s ip %s outbound-max-bw 10000000" % (self.rtrDic1_ipv4_ipv6[key][0], self.v1[3]), timeout=300)                    
                    time.sleep(5)
            else:
                self.step.genInfo(" config %s" % self.rtrDic1_ipv4_ipv6[key][0])
                self.spsessions[0].execute( "no system router %s " % self.v1[0], timeout=300) 
                time.sleep(5)
                if key == "lan2":
                    #self.spsessions[0].execute("interface lan2 port-type SFP", timeout=300)
                    self.Config_Port_Type("lan2")
                    time.sleep(5)
                self.spsessions[0].execute(" system router %s create interface %s lan" % (self.rtrDic1_ipv4_ipv6[key][0], key), timeout=300)
                time.sleep(5)
                self.spsessions[0].execute(" system router %s ip %s /24 nexthop %s vlan 0" % (self.rtrDic1_ipv4_ipv6[key][0], self.v1[1], self.v1[2]), timeout=300)   
                time.sleep(10)                
                if self.rtrDic1_ipv4_ipv6[key][3] != "none":
                    self.spsessions[0].execute(" system router %s ip %s /120 nexthop %s vlan 0" % (self.rtrDic1_ipv4_ipv6[key][0], self.v1[3], self.v1[4]), timeout=300)
                    time.sleep(5)

    def config_blan0(self, number, x):
        blannumber = "blan"+number
        self.step.genInfo("blannumber = %s" % blannumber)
        
        linka = {blannumber:{"portlist":x,"mtu":"1500"},"isforceDelete":True}
        appliancePostBySp(RestURL.LINK_BONDING, linka, self.sps[0])
        
        self.mr = applianceGetBySp(RestURL.LINK_BONDING, self.sps[0])
        self.step.genInfo(json.dumps(self.mr,indent=4))

        self.out1 = self.spsessions[0].execute("show interf %s brief" % blannumber)
        self.step.genInfo(self.out1)
        self.m100 = re.search('Admin up:\s+(\w+)', self.out1)
        self.m200 = re.search('Link up:\s+(\w+)', self.out1)
        if self.m100 != None:
            self.step.genInfo(self.m100.group())
            self.step.genInfo(self.m100.group(1))
            self.badmin = self.m100.group(1)
            self.step.genInfo(self.badmin)
                                
        if self.m200 != None:
            self.step.genInfo(self.m200.group())
            self.step.genInfo(self.m200.group(1))
            self.blink = self.m200.group(1)
            self.step.genInfo(self.blink)

        return self.badmin, self.blink   




    def config_bwan0(self, number, x):
        bwannumber = "bwan"+number
        self.step.genInfo("bwannumber = %s" % bwannumber)
        
        linka = {bwannumber:{"portlist":x,"mtu":"1500"},"isforceDelete":True}
        appliancePostBySp(RestURL.LINK_BONDING, linka, self.sps[0])
        #linka = {"bwan0":{"bwan0":x,"mtu":"1500"},"isforceDelete":True}
        #appliancePostBySp(RestURL.LINK_BONDING, linka, self.sps[0])

        self.mr = applianceGetBySp(RestURL.LINK_BONDING, self.sps[0])
        self.step.genInfo(json.dumps(self.mr,indent=4))

        self.out1 = self.spsessions[0].execute("show interf %s brief" % bwannumber)
        self.step.genInfo(self.out1)
        self.m100 = re.search('Admin up:\s+(\w+)', self.out1)
        self.m200 = re.search('Link up:\s+(\w+)', self.out1)
        if self.m100 != None:
            self.step.genInfo(self.m100.group())
            self.step.genInfo(self.m100.group(1))
            self.badmin = self.m100.group(1)
            self.step.genInfo(self.badmin)
                                
        if self.m200 != None:
            self.step.genInfo(self.m200.group())
            self.step.genInfo(self.m200.group(1))
            self.blink = self.m200.group(1)
            self.step.genInfo(self.blink)

        return self.badmin, self.blink




    def clean_static_routes_nexus(self):
        self.vlan_ipwith_0_24 = self.vlan_ipwith_0+'/24'
        self.tlen = len(self.arista_ip)
        self.tlen = self.tlen+1
        self.vr_names = self.wan_switch1
        if len(self.vr_names) > 0:
            self.vrs = createSpecificVRInfo(self.vr_names)   
        time.sleep(10)                
        self.vrs[0]['vr_sess'].flush()
        self.vrs[0]['vr_sess'].execute("config t\n")        
        
        for c in range(1,int(self.tlen),2):
            self.step.genInfo(self.arista_ip[c])
            self.m1 = re.search('\d+\.\d+\.\d+', self.arista_ip[c])
            if self.m1 != None:
                self.get3partA = self.m1.group()
                self.get3partB = self.get3partA+'.0'+'/24'
                for d in self.dut_wan_ip:
                    self.step.genInfo(d)
                    try:
                        if int(d) == False:
                            self.step.genInfo("Skip the %s" % d)
                    except:
                        self.step.genInfo("no ip route %s %s\n" % (self.get3partB, d))
                        self.vrs[0]['vr_sess'].execute("no ip route %s %s\n" % (self.get3partB, d)) 
                        self.vrs[0]['vr_sess'].execute("no ip route %s %s\n" % (self.get3partB, d))
                        self.step.genInfo("no ip route %s %s\n" % (self.get3partB, d))
                        self.vrs[0]['vr_sess'].execute("no ip route %s %s\n" % (self.get3partB, self.app_vlan_ip)) 
                        self.vrs[0]['vr_sess'].execute("no ip route %s %s\n" % (self.get3partB, self.app_vlan_ip))
                        
                        self.step.genInfo("no ip route %s %s\n" % (self.vlan_ipwith_0_24, d))               
                        self.vrs[0]['vr_sess'].execute("no ip route %s %s\n" % (self.vlan_ipwith_0_24, d))            
                        self.vrs[0]['vr_sess'].execute("no ip route %s %s\n" % (self.vlan_ipwith_0_24, d))
                        
                        self.step.genInfo("no ip route %s %s\n" % (self.vlan_ipwith_0_24, (lab_credentials.get('ip_2108'))))               
                        self.vrs[0]['vr_sess'].execute("no ip route %s %s\n" % (self.vlan_ipwith_0_24, (lab_credentials.get('ip_2108'))))            
                        self.vrs[0]['vr_sess'].execute("no ip route %s %s\n" % (self.vlan_ipwith_0_24, (lab_credentials.get('ip_2108'))))
                        
                        self.step.genInfo("no ip route %s %s\n" % (self.vlan_ipwith_0_24, (lab_credentials.get('ip_2108'))))               
                        self.vrs[0]['vr_sess'].execute("no ip route %s %s\n" % (self.vlan_ipwith_0_24, (lab_credentials.get('ip_2364'))))            
                        self.vrs[0]['vr_sess'].execute("no ip route %s %s\n" % (self.vlan_ipwith_0_24, (lab_credentials.get('ip_2364'))))

        self.vrs[0]['vr_sess'].close()
        


    def clean_static_routes_arista(self):
        self.vlan_ipwith_0_24 = self.vlan_ipwith_0+'/24'
        self.tlen = len(self.nexus_ip)
        self.tlen = self.tlen+1
        self.vr_names = self.lan_switch1
        if len(self.vr_names) > 0:
            self.vrs = createSpecificVRInfo_1(self.vr_names)   
        time.sleep(10)                
        self.vrs[0]['vr_sess'].flush()
        self.vrs[0]['vr_sess'].execute("enable \n")
        self.vrs[0]['vr_sess'].execute("config t\n")
        for c in range(1,int(self.tlen),2):
            self.step.genInfo(self.nexus_ip[c])
            self.m1 = re.search('\d+\.\d+\.\d+', self.nexus_ip[c])
            if self.m1 != None:
                self.get3partA = self.m1.group()
                self.get3partB = self.get3partA+'.0'+'/24'
                for d in self.dut_lan_ip:
                    self.step.genInfo(d)
                    try:
                        if int(d) == False:
                            self.step.genInfo("Skip the %s" % d)
                    except:
                        self.step.genInfo("no ip route %s %s\n" % (self.get3partB, d))
                        self.vrs[0]['vr_sess'].execute("no ip route %s %s\n" % (self.get3partB, d))
                        self.vrs[0]['vr_sess'].execute("no ip route %s %s\n" % (self.get3partB, d))
                        self.step.genInfo("no ip route %s %s\n" % (self.get3partB, d))
                        self.vrs[0]['vr_sess'].execute("no ip route %s %s\n" % (self.get3partB, self.app_vlan_ip ))
                        self.vrs[0]['vr_sess'].execute("no ip route %s %s\n" % (self.get3partB, self.app_vlan_ip ))
                        
                        self.step.genInfo("no ip route %s %s\n" % (self.vlan_ipwith_0_24, d))               
                        self.vrs[0]['vr_sess'].execute("no ip route %s %s\n" % (self.vlan_ipwith_0_24, d))   
                        self.vrs[0]['vr_sess'].execute("no ip route %s %s\n" % (self.vlan_ipwith_0_24, d))   
                        

        self.vrs[0]['vr_sess'].close()

        
    def delete_arista_static_todut_twan0_nexus(self):  
        rtra, ipa, nha = self.get_rtr_ip_nexthop(self.twan0_transceiver[0])
        self.m2 = re.search(r'\d+\.\d+\.\d+', ipa)
        if self.m2 != None: 
            self.step.genInfo(self.m2.group())
            self.get3part1 = self.m2.group()
        self.tocisco = self.get3part1+'.0'+'/'+'24'
        self.step.genInfo("tocisco = %s" % self.tocisco)
        self.tociscoAll_0 = self.get3part1+'.0'
        self.step.genInfo("tociscoAll_0 = %s" % self.tociscoAll_0) 
        
        self.vr_names_tlan0 = self.lan_switch1
        if len(self.vr_names_tlan0) > 0:
            self.vrs_tlan0 = createSpecificVRInfo_1(self.vr_names_tlan0)             
        time.sleep(10)           
        self.vrs_tlan0[0]['vr_sess'].flush()
        self.vrs_tlan0[0]['vr_sess'].execute("enable\n")   
        self.vrs_tlan0[0]['vr_sess'].execute("config t\n")
        
        self.step.genStep(" Arista delete the static route. ")
        bignumber = int(self.lan_number)+1
        for a1 in range(1, bignumber):         
            self.step.genInfo(" no ip route %s %s\n" % (self.tocisco, self.drive_data["dut_lan_ip"][a1]))  
            self.vrs_tlan0[0]['vr_sess'].execute("no ip route %s %s\n" % (self.tocisco, self.drive_data["dut_lan_ip"][a1]))
            time.sleep(2)
            self.vrs_tlan0[0]['vr_sess'].execute("no ip route %s %s\n" % (self.tocisco, self.drive_data["dut_lan_ip"][a1]))
            time.sleep(2)
            self.vrs_tlan0[0]['vr_sess'].execute("no ip route %s %s\n" % (self.tocisco, self.drive_data["dut_lan_ip"][a1]))    
        self.vrs_tlan0[0]['vr_sess'].close()            
        
        
        
        

    def delete_nexus_static_todut_tlan0_arista(self):
        ###############################################
        # get tlan0 nexthop
        rtra_tlan0, ipa_tlan0, nha_tlan0 = self.get_rtr_ip_nexthop(self.A_interface_with_tg)
        self.step.genInfo(" TLAN0 info ")
        self.step.genInfo(" rtra_tlan0 = %s" % rtra_tlan0)
        self.step.genInfo(" ipa_tlan0 = %s" % ipa_tlan0)
        self.step.genInfo(" nha_tlan0 = %s" % nha_tlan0)                
        #self.get3part = self.get3part(ipa_tlan0)
        self.m2 = re.search(r'\d+\.\d+\.\d+', ipa_tlan0)
        if self.m2 != None: 
            self.step.genInfo(self.m2.group())
            self.get3part1 = self.m2.group()
        self.toarista = self.get3part1+'.0'+'/'+'24'
        self.step.genInfo("tocisco = %s" % self.toarista)
        self.toaristaAll_0 = self.get3part1+'.0'
        self.step.genInfo("tociscoAll_0 = %s" % self.toaristaAll_0)    
    
    
    
        self.vr_names = self.wan_switch1
        if len(self.vr_names) > 0:
            self.vrs = createSpecificVRInfo(self.vr_names)   
        time.sleep(10)                
        self.vrs[0]['vr_sess'].flush()
        self.vrs[0]['vr_sess'].execute("config t\n")
        bignumber = int(self.wan_number)+1
        for a1 in range(1, bignumber): 
                 
            self.step.genStep(" Cisco delete the static route. ")
            self.step.genInfo(" no ip route %s %s\n" % (self.toarista, self.drive_data["dut_wan_ip"][a1]))
            
            
            self.vrs[0]['vr_sess'].execute("no ip route %s %s\n" % (self.toarista, self.drive_data["dut_wan_ip"][a1]))
            time.sleep(2)
            self.vrs[0]['vr_sess'].execute("no ip route %s %s\n" % (self.toarista, self.drive_data["dut_wan_ip"][a1]))
            time.sleep(2)
            self.vrs[0]['vr_sess'].execute("no ip route %s %s\n" % (self.toarista, self.drive_data["dut_wan_ip"][a1]))     
        self.vrs[0]['vr_sess'].close()


    def detect_deploy_rtr_1(self,a1):
        flag10 = 0
        self.out1 = self.spsessions[0].execute("internal query iterate subtree /cn/tunneld/system/config/router" )
        self.step.genInfo(self.out1)
        self.m1 = re.findall('%s' % a1, self.out1)
        self.step.genInfo(" *** following is mmatch m1 ***")
        self.step.genInfo(self.m1)
        self.step.genInfo(" *** following is mmatch m1 end ***")
        m1_long = len(self.m1)
        self.step.genInfo("len m1 = %s" % m1_long)
        if len(self.m1) <= 4: 
            self.len1 = len(self.m1)
            self.step.genInfo(" **** total length = %s ****" % self.len1)
            self.step.genInfo(self.len1)
            #self.spsessions[0].execute("config t")
            self.spsessions[0].execute("internal set delete - /cn/tunneld/system/config/router/rtr%s" % a1)
            flag10 = 1
        else:
            self.step.genInfo(" rtr%s is OK." % a1)
            flag10 = 0
                
        return flag10
                


    def detect_deploy_rtr(self):
        for a1 in range(1,(int(self.rtr_number)+1)):
            self.out1 = self.spsessions[0].execute("internal query iterate subtree /cn/tunneld/system/config/router" )
            self.step.genInfo(self.out1)
            rtrname = 'rtr'+'%s' % a1
            self.step.genInfo('rtrname = %s' % rtrname)
            self.m1 = re.findall('rtr%s' % a1, self.out1)
            self.step.genInfo(" *** following is mmatch m1= %s ***" % rtrname)
            self.step.genInfo(self.m1)
            self.step.genInfo(" *** following is mmatch m1 end ***")
            if len(self.m1) <= 4: 
                self.len1 = len(self.m1)
                self.step.genInfo(" **** total length = %s ****" % self.len1)
                self.step.genInfo(self.len1)
                #self.spsessions[0].execute("config t")
                self.spsessions[0].execute("internal set delete - /cn/tunneld/system/config/router/rtr%s" % a1)
            else:
                self.step.genInfo(" rtr%s is OK." % a1)
                
        return self.m1
        

    def recover_deploy_rtr(self, interf):
        self.gotRTR = []
        self.step.genInfo(json.dumps(self.rtrDic1_ipv4_ipv6,indent=4))
        self.step.genInfo(" input interf = %s" % interf)
        for key in list(self.rtrDic1_ipv4_ipv6.keys()):
            if self.rtrDic1_ipv4_ipv6[key][0] == interf:
                self.gotRTR = self.rtrDic1_ipv4_ipv6[key]
                self.step.genInfo(self.gotRTR)
                break
        self.step.genInfo("gotRTR long = %s" % len(self.gotRTR))
        if len(self.gotRTR) == 0:
            self.step.genInfo("No such rtr number")
        else:
            self.m20 = re.search('wan', key)
            self.spsessions[0].execute("no system router %s" % interf)
            if self.m20 != None:
            
                self.spsessions[0].execute("system router %s create interface %s wan" % (interf, key))
                time.sleep(3)
                self.spsessions[0].execute("system router %s ip %s /24 nexthop %s vlan 0" % (interf, self.rtrDic1_ipv4_ipv6[key][1], self.rtrDic1_ipv4_ipv6[key][2]))
                time.sleep(3)
                self.spsessions[0].execute("system router %s ip %s outbound-max-bw 10000000" % (interf, self.rtrDic1_ipv4_ipv6[key][1]))
                time.sleep(20)
                if self.rtrDic1_ipv4_ipv6[key][3] != "none":
                    self.spsessions[0].execute("system router %s ip %s /120 nexthop %s vlan 0" % (interf, self.rtrDic1_ipv4_ipv6[key][3], self.rtrDic1_ipv4_ipv6[key][4]))
                    self.spsessions[0].execute("system router %s ip %s outbound-max-bw 10000000" % (interf, self.rtrDic1_ipv4_ipv6[key][3]))
                    time.sleep(5)
            else:
                self.spsessions[0].execute("system router %s create interface %s lan" % (interf, key))
                time.sleep(3)
                self.spsessions[0].execute("system router %s ip %s /24 nexthop %s vlan 0" % (interf, self.rtrDic1_ipv4_ipv6[key][1], self.rtrDic1_ipv4_ipv6[key][2])) 
                time.sleep(20)            
                if self.rtrDic1_ipv4_ipv6[key][3] != "none":
                    self.spsessions[0].execute("system router %s ip %s /120 nexthop %s vlan 0" % (interf, self.rtrDic1_ipv4_ipv6[key][3], self.rtrDic1_ipv4_ipv6[key][4]))
        

    def recover_deploy_rtr_1(self, interf):
        self.gotRTR = []
        self.step.genInfo(json.dumps(self.rtrDic2,indent=4))
        self.step.genInfo(" input interf = %s" % interf)
        for key in list(self.rtrDic2.keys()):
            if self.rtrDic2[key][0] == interf:
                self.gotRTR = self.rtrDic2[key]
                self.step.genInfo(self.gotRTR)
                break
        self.step.genInfo("gotRTR long = %s" % len(self.gotRTR))
        if len(self.gotRTR) == 0:
            self.step.genInfo("No such rtr number")
        else:
            self.m20 = re.search('wan', key)
            if self.m20 != None:
                self.spsessions[0].execute("system router %s create interface %s wan" % (interf, key))
                time.sleep(3)
                self.spsessions[0].execute("system router %s ip %s /24 nexthop %s vlan 0" % (interf, self.rtrDic2[key][1], self.rtrDic2[key][2]))
                time.sleep(3)
                self.spsessions[0].execute("system router %s ip %s outbound-max-bw 10000000" % (interf, self.rtrDic2[key][1]))
                time.sleep(20)
            else:
                self.spsessions[0].execute("system router %s create interface %s lan" % (interf, key))
                time.sleep(3)
                self.spsessions[0].execute("system router %s ip %s /24 nexthop %s vlan 0" % (interf, self.rtrDic2[key][1], self.rtrDic2[key][2])) 
                time.sleep(20)            







    def delete_arista_static_Vlan_route(self):
        #rtra, ipa, nha = self.get_rtr_ip_nexthop(interf)    
        self.step.genInfo("ip route %s %s \n" % (self.tg1_ipa_24, self.app_vlan_ip))
        for a1 in range(2):
            self.vr_names_tlan0 = self.lan_switch1
            if len(self.vr_names_tlan0) > 0:
                self.vrs_tlan0 = createSpecificVRInfo_1(self.vr_names_tlan0)   
            time.sleep(15)  
                
            self.vrs_tlan0[0]['vr_sess'].flush() 
            self.vrs_tlan0[0]['vr_sess'].execute("enable \n")
            self.vrs_tlan0[0]['vr_sess'].execute("config t \n")  
            # no ip route <redacted-ip> 255.255.255.0 <redacted-ip> 
                
            self.vrs_tlan0[0]['vr_sess'].execute("no ip route %s %s \n" % (self.tg1_ipa_24, self.app_vlan_ip))
            self.vrs_tlan0[0]['vr_sess'].execute("no ip route %s %s \n" % (self.tg1_ipa_24, self.app_vlan_ip))
            self.vrs_tlan0[0]['vr_sess'].close()
            time.sleep(5)





    def add_arista_static_Vlan_route(self):
        #rtra, ipa, nha = self.get_rtr_ip_nexthop(interf)    
        self.step.genInfo("ip route %s %s \n" % (self.tg1_ipa_24, self.app_vlan_ip))
        for a1 in range(2):
            self.vr_names_tlan0 = self.lan_switch1
            if len(self.vr_names_tlan0) > 0:
                self.vrs_tlan0 = createSpecificVRInfo_1(self.vr_names_tlan0)   
            time.sleep(15)  
                
            self.vrs_tlan0[0]['vr_sess'].flush() 
            self.vrs_tlan0[0]['vr_sess'].execute("enable \n")
            self.vrs_tlan0[0]['vr_sess'].execute("config t \n")  
            # no ip route <redacted-ip> 255.255.255.0 <redacted-ip> 
                
            self.vrs_tlan0[0]['vr_sess'].execute("ip route %s %s \n" % (self.tg1_ipa_24, self.app_vlan_ip))
            self.vrs_tlan0[0]['vr_sess'].execute("ip route %s %s \n" % (self.tg1_ipa_24, self.app_vlan_ip))
            self.vrs_tlan0[0]['vr_sess'].close()
            time.sleep(5)




    def vlan2200_add_tlan_arista_vlan(self, x):
        for key in list(self.switch2_tlan_appliance.keys()):
            if key == x:
                self.switch1_interf = self.switch2_tlan_appliance[key]
        #self.step.genStep(" Following Appliance and Switch1. ")
        self.step.genInfo(" Appliance interface = %s " % x)
        self.step.genInfo(" Switch1 interface = %s " % self.switch1_interf)     
    
        self.vr_names = self.lan_switch1
        if len(self.vr_names) > 0:
            self.vrs = createSpecificVRInfo_1(self.vr_names)   
        time.sleep(10)                
        self.vrs[0]['vr_sess'].flush()
        
        for y1 in range(5):
            self.vrs[0]['vr_sess'].flush()
            self.step.genInfo(" loop y1 = %s" % y1)
            self.step.genInfo(" switch1_interf = %s" % self.switch1_interf)
            self.switchInfo = self.vrs[0]['vr_sess'].execute("sh run interface %s\n" % self.switch1_interf)
            self.step.genInfo(self.switchInfo)
            self.switchInfo = self.switchInfo.split('\n')
            self.step.genInfo(" ========================== ")
            self.step.genInfo(self.switchInfo)
            self.step.genInfo(" ========================== ")
            if len(self.switchInfo) > 5:
                break           
        self.vrs[0]['vr_sess'].close()
        
        self.switchInfo2 = [b1.strip('\r') for b1 in self.switchInfo]
        self.step.genInfo(list(self.switchInfo2))
                          
        m1 = re.search('eth', self.switch1_interf)
        if m1 != None:
            self.getSlotPort = self.switch1_interf.strip('eth')
            self.find = "interface Ethernet"+self.getSlotPort
            for y2 in self.switchInfo2:
                if y2 == self.find:
                    self.index = self.switchInfo2.index(y2)        
        self.switchOut1 = self.switchInfo2[self.index::]
        self.step.genInfo(self.switchOut1)
        for y3 in self.switchOut1:
            self.m1 = re.search('trunk allowed vlan', y3)
            if self.m1 != None:
                self.gotit = y3
                break
        self.step.genInfo("addVlan_arista = %s" % self.gotit)

        self.gotit1 = self.gotit+','+self.vlan_number
        self.step.genInfo("vlan new_allowed gotit1 = %s" % self.gotit1)
        self.vr_names = self.lan_switch1
        if len(self.vr_names) > 0:
            self.vrs = createSpecificVRInfo_1(self.vr_names)   
        time.sleep(10)                
        self.vrs[0]['vr_sess'].flush()
        self.vrs[0]['vr_sess'].execute("enable\n")
        self.vrs[0]['vr_sess'].execute("config t\n")
        self.vrs[0]['vr_sess'].execute("interface %s\n" % self.switch1_interf)
        self.vrs[0]['vr_sess'].execute("interface %s\n" % self.switch1_interf)
        self.vrs[0]['vr_sess'].execute(self.gotit1)
        self.vrs[0]['vr_sess'].execute("\n")
        self.vrs[0]['vr_sess'].execute(self.gotit1)
        self.vrs[0]['vr_sess'].execute("\n")
        self.vrs[0]['vr_sess'].execute(self.gotit1)
        self.vrs[0]['vr_sess'].execute("\n")
        self.vrs[0]['vr_sess'].close()

        self.vr_names = self.lan_switch1
        if len(self.vr_names) > 0:
            self.vrs = createSpecificVRInfo_1(self.vr_names)   
        time.sleep(10)                
        self.vrs[0]['vr_sess'].flush()
        
        for y1 in range(5):
            self.vrs[0]['vr_sess'].flush()
            self.step.genInfo(" loop y1 = %s" % y1)
            self.step.genInfo(" switch1_interf = %s" % self.switch1_interf)
            self.switchInfo10 = self.vrs[0]['vr_sess'].execute("sh run interface %s\n" % self.switch1_interf)
            self.step.genInfo(self.switchInfo10)
            self.switchInfo20 = self.switchInfo10.split('\n')
            self.step.genInfo(" ========================== ")
            self.step.genInfo(self.switchInfo20)
            self.step.genInfo(" ========================== ")
            if len(self.switchInfo20) > 5:
                break           
        self.vrs[0]['vr_sess'].close()

        self.switchInfo2 = [b1.strip('\r') for b1 in self.switchInfo20]
        self.step.genInfo(list(self.switchInfo2))
                          
        m1 = re.search('eth', self.switch1_interf)
        if m1 != None:
            self.getSlotPort = self.switch1_interf.strip('eth')
            self.find = "interface Ethernet"+self.getSlotPort
            for y2 in self.switchInfo2:
                if y2 == self.find:
                    self.index = self.switchInfo2.index(y2)    
        self.switchOut1 = self.switchInfo2[self.index::]
        self.step.genInfo(self.switchOut1)
        for y3 in self.switchOut1:
            self.m1 = re.search('trunk allowed vlan', y3)
            if self.m1 != None:
                self.gotit = y3
                self.m2 = re.search(r'2200',self.gotit)
                if self.m2 != None:
                    self.step.genInfo(" Succeed to ADD vlan 2200. ")
                    return True
                else:
                    return False                
        

    



    def vlan2200_add_tg2_arista_vlan(self, tlan_vlan):
        self.tlan_vlanOn_L3Switch = tlan_vlan
        self.vr_names_tlan0 = self.lan_switch1
        if len(self.vr_names_tlan0) > 0:
            self.vrs_tlan0 = createSpecificVRInfo_1(self.vr_names_tlan0)   
        time.sleep(15)  
            
        self.vrs_tlan0[0]['vr_sess'].flush() 
        self.vrs_tlan0[0]['vr_sess'].execute("enable \n")        
        
                  
        for y1 in range(5):
            self.vrs_tlan0[0]['vr_sess'].flush()
            self.step.genInfo(" loop y1 = %s" % y1)
            self.step.genInfo(" tg2_interfOn_L3Switch = %s" % self.tg2_interfOn_L3Switch)
            #self.wanvrs_0['vr_sess'].flush()
            self.switchInfo1 = self.vrs_tlan0[0]['vr_sess'].execute("sh run interface %s\n" % self.tg2_interfOn_L3Switch)
            self.step.genInfo(self.switchInfo1)
            self.switchInfo1 = self.switchInfo1.split('\n')
            self.step.genInfo(" ========= switchInfo1 ========== ")
            self.step.genInfo(self.switchInfo1)
            self.step.genInfo(" ========= switchInfo1 end=========== ")
            if len(self.switchInfo1) > 4:
                break   
                                            
        self.switchInfo3 = [b1.strip('\r') for b1 in self.switchInfo1]
        self.step.genInfo(" === switchInfo3 ==== ")
        self.step.genInfo(list(self.switchInfo3))
        self.step.genInfo(" ========================== ")
                                       
        m1 = re.search('eth', self.tg2_interfOn_L3Switch)
        if m1 != None:
            self.getSlotPort = self.tg2_interfOn_L3Switch.strip('eth')
            self.find = "interface Ethernet"+self.getSlotPort
            self.step.genInfo(" =========== find ========== ")
            self.step.genInfo(self.find)
            self.step.genInfo(" =========== find end =========== ")
            for y2 in self.switchInfo3:
                self.step.genInfo(y2)
                if y2 == self.find:
                    self.index = self.switchInfo3.index(y2)
                    
        self.switchOut2 = self.switchInfo3[self.index::]
        self.step.genInfo(" === following is switchOut2 === ")
        self.step.genInfo(self.switchOut2)
        for y4 in self.switchOut2:
            self.m1 = re.search('trunk allowed vlan', y4)
            if self.m1 != None:
                self.allowed_tg2= y4
        self.step.genInfo(" ======================= ")
        self.step.genInfo("tg2 allowed before add vlan 2200= %s" % self.allowed_tg2) 
        
        
        ##############################################################
        # Add tlan vlan in L3 Switch      
        self.step.genStep(" Add %s vlan 2200 to tg2 allowed vlan." % tlan_vlan)   

        self.newallowed_tg2 = self.allowed_tg2 + ', ' + self.vlan_number
        self.step.genInfo(" plus vlan 2200 - newallowed_tg2 = %s" % self.newallowed_tg2)
        self.vrs_tlan0[0]['vr_sess'].close()
        
        for a1 in range(2):
            self.vr_names_tlan0 = self.lan_switch1
            if len(self.vr_names_tlan0) > 0:
                self.vrs_tlan0 = createSpecificVRInfo_1(self.vr_names_tlan0)   
            time.sleep(15)  
            
            self.vrs_tlan0[0]['vr_sess'].flush() 
            self.vrs_tlan0[0]['vr_sess'].execute("enable \n")
            self.vrs_tlan0[0]['vr_sess'].execute("config t \n")   
            self.vrs_tlan0[0]['vr_sess'].execute("interface %s\n" % self.tg2_interfOn_L3Switch)  
            self.vrs_tlan0[0]['vr_sess'].execute("interface %s\n" % self.tg2_interfOn_L3Switch)
            self.vrs_tlan0[0]['vr_sess'].execute("%s \n" % self.newallowed_tg2)   
            self.vrs_tlan0[0]['vr_sess'].execute("%s \n" % self.newallowed_tg2)
            self.vrs_tlan0[0]['vr_sess'].close()     
    
        self.vr_names_tlan0 = self.lan_switch1
        if len(self.vr_names_tlan0) > 0:
            self.vrs_tlan0 = createSpecificVRInfo_1(self.vr_names_tlan0)   
        time.sleep(15)  
            
        self.vrs_tlan0[0]['vr_sess'].flush() 
        self.vrs_tlan0[0]['vr_sess'].execute("enable \n")        
        
                  
        for y1 in range(5):
            self.vrs_tlan0[0]['vr_sess'].flush()
            self.step.genInfo(" loop y1 = %s" % y1)
            self.step.genInfo(" tg2_interfOn_L3Switch = %s" % self.tg2_interfOn_L3Switch)
            #self.wanvrs_0['vr_sess'].flush()
            self.switchInfo1 = self.vrs_tlan0[0]['vr_sess'].execute("sh run interface %s\n" % self.tg2_interfOn_L3Switch)
            self.step.genInfo(self.switchInfo1)
            self.switchInfo1 = self.switchInfo1.split('\n')
            self.step.genInfo(" ========= switchInfo1 ========== ")
            self.step.genInfo(self.switchInfo1)
            self.step.genInfo(" ========= switchInfo1 end=========== ")
            if len(self.switchInfo1) > 4:
                break   
                                            
        self.switchInfo3 = [b1.strip('\r') for b1 in self.switchInfo1]
        self.step.genInfo(" === switchInfo3 ==== ")
        self.step.genInfo(list(self.switchInfo3))
        self.step.genInfo(" ========================== ")
                                       
        m1 = re.search('eth', self.tg2_interfOn_L3Switch)
        if m1 != None:
            self.getSlotPort = self.tg2_interfOn_L3Switch.strip('eth')
            self.find = "interface Ethernet"+self.getSlotPort
            self.step.genInfo(" =========== find ========== ")
            self.step.genInfo(self.find)
            self.step.genInfo(" =========== find end =========== ")
            for y2 in self.switchInfo3:
                self.step.genInfo(y2)
                if y2 == self.find:
                    self.index = self.switchInfo3.index(y2)
                    
        self.switchOut2 = self.switchInfo3[self.index::]
        self.step.genInfo(" === following is switchOut2 === ")
        self.step.genInfo(self.switchOut2)
        for y4 in self.switchOut2:
            self.m1 = re.search('trunk allowed vlan', y4)
            if self.m1 != None:
                self.allowed_tg2= y4
                self.m10 = re.search('2200', self.allowed_tg2)
                if self.m10 != None:
                    return True
                else:
                    return False                
    
    
    def justDelete_vlan2200_Arista(self):
        self.vr_names = self.lan_switch1
        if len(self.vr_names) > 0:
            self.vrs = createSpecificVRInfo_1(self.vr_names)   
        time.sleep(10)                
        self.vrs[0]['vr_sess'].flush()
        
        self.vrs[0]['vr_sess'].execute("enable \n")
        self.vrs[0]['vr_sess'].execute("config t\n")
        self.vrs[0]['vr_sess'].execute("no interface vlan2200\n") 
        self.vrs[0]['vr_sess'].execute("no vlan 2200\n")         
        self.vrs[0]['vr_sess'].close()


    def justConfig_vlan2200_Arista(self):
        self.vr_names = self.lan_switch1
        if len(self.vr_names) > 0:
            self.vrs = createSpecificVRInfo_1(self.vr_names)   
        time.sleep(10)                
        self.vrs[0]['vr_sess'].flush()
        
        self.vrs[0]['vr_sess'].execute("enable \n")
        self.vrs[0]['vr_sess'].execute("config t\n\n")
        self.vrs[0]['vr_sess'].execute("vlan 2200\n")
        self.vrs[0]['vr_sess'].execute("state active\n")
        self.vrs[0]['vr_sess'].execute("state active\n")
        self.vrs[0]['vr_sess'].execute("no shut\n")
        self.vrs[0]['vr_sess'].execute("no shut\n")
        self.vrs[0]['vr_sess'].execute("interface vlan2200\n")   
        self.vrs[0]['vr_sess'].execute("no shut\n")        
        self.vrs[0]['vr_sess'].close()   



    def configVlan_arista(self):
        for aa in range(2):
            self.vr_names = self.lan_switch1
            if len(self.vr_names) > 0:
                self.vrs = createSpecificVRInfo_1(self.vr_names)   
            time.sleep(10)                
            self.vrs[0]['vr_sess'].flush()
        
            self.vrs[0]['vr_sess'].execute("enable \n")
            self.vrs[0]['vr_sess'].execute("config t\n")
            self.vrs[0]['vr_sess'].execute("vlan 2200\n")
            self.vrs[0]['vr_sess'].execute("state active\n")
            self.vrs[0]['vr_sess'].execute("state active\n")
            self.vrs[0]['vr_sess'].execute("no shut\n")
            self.vrs[0]['vr_sess'].execute("no shut\n")
            self.vrs[0]['vr_sess'].execute("interface vlan2200\n")
            #self.switch_vlan_ip_mask = self.switch_vlan_ip+'/24'
            self.vrs[0]['vr_sess'].execute((("ip address %s 255.255.255.0\n")) % self.switch_vlan_ip)
            self.vrs[0]['vr_sess'].execute("no shut\n")
            self.vrs[0]['vr_sess'].execute("no shut\n")
            self.vrs[0]['vr_sess'].close()    


    def justDelete_vlan2200_Nexus(self):
        self.vr_names = self.wan_switch1
        if len(self.vr_names) > 0:
            self.vrs = createSpecificVRInfo(self.vr_names)   
        time.sleep(10)                
        self.vrs[0]['vr_sess'].flush()
        self.vrs[0]['vr_sess'].execute("config t\n")
        self.vrs[0]['vr_sess'].execute("no inter vlan2200\n")
        self.vrs[0]['vr_sess'].execute("no vlan 2200\n")
        self.vrs[0]['vr_sess'].close()
        

    def configVlan_Nexus(self):
        self.vr_names = self.wan_switch1
        if len(self.vr_names) > 0:
            self.vrs = createSpecificVRInfo(self.vr_names)   
        time.sleep(10)                
        self.vrs[0]['vr_sess'].flush()
        self.vrs[0]['vr_sess'].execute("config t\n")
        self.vrs[0]['vr_sess'].execute("vlan 2200\n")
        self.vrs[0]['vr_sess'].execute("state active\n")
        self.vrs[0]['vr_sess'].execute("state active\n")
        self.vrs[0]['vr_sess'].execute("no shut\n")
        self.vrs[0]['vr_sess'].execute("no shut\n")
        self.vrs[0]['vr_sess'].execute("interface vlan2200\n")
        #self.switch_vlan_ip_mask = self.switch_vlan_ip+'/24'
        self.vrs[0]['vr_sess'].execute((("ip address %s 255.255.255.0\n")) % self.switch_vlan_ip)
        self.vrs[0]['vr_sess'].execute("no shut\n")
        self.vrs[0]['vr_sess'].execute("no shut\n")
        self.vrs[0]['vr_sess'].close()
        
        
        
    def getOriginalVlan_Nexus(self, x):
        for key in list(self.switch1_twan_appliance.keys()):
            if key == x:
                self.switch1_interf = self.switch1_twan_appliance[key]
        #self.step.genStep(" Following Appliance and Switch1. ")
        self.step.genInfo(" Appliance interface = %s " % x)
        self.step.genInfo(" Switch1 interface = %s " % self.switch1_interf)     
    
        self.vr_names = self.wan_switch1
        if len(self.vr_names) > 0:
            self.vrs = createSpecificVRInfo(self.vr_names)   
        time.sleep(10)                
        self.vrs[0]['vr_sess'].flush()


        for y1 in range(5):
            self.vrs[0]['vr_sess'].flush()
            self.step.genInfo(" loop y1 = %s" % y1)
            self.step.genInfo(" switch1_interf = %s" % self.switch1_interf)
            self.switchInfo = self.vrs[0]['vr_sess'].execute("sh run interface %s\n" % self.switch1_interf)
            self.step.genInfo(self.switchInfo)
            self.switchInfo = self.switchInfo.split('\n')
            self.step.genInfo(" ========================== ")
            self.step.genInfo(self.switchInfo)
            self.step.genInfo(" ========================== ")
            if len(self.switchInfo) > 5:
                break   
                                            
        self.switchInfo2 = [b1.strip('\r') for b1 in self.switchInfo]
        self.step.genInfo(list(self.switchInfo2))
        self.step.genInfo(" ========================== ")
        self.vrs[0]['vr_sess'].close()         
                 
        m1 = re.search('eth', self.switch1_interf)
        if m1 != None:
            self.getSlotPort = self.switch1_interf.strip('eth')
            self.find = "interface Ethernet"+self.getSlotPort
            for y2 in self.switchInfo2:
                if y2 == self.find:
                    self.index = self.switchInfo2.index(y2)
        self.switchOut1 = self.switchInfo2[self.index::]
        self.step.genInfo(self.switchOut1)
        for y3 in self.switchOut1:
            self.m1 = re.search('trunk allowed vlan', y3)
            if self.m1 != None:
                self.allowed = y3
        self.step.genInfo(" ======================= ")
        self.step.genInfo("origin allowed = %s" % self.allowed) 
        return self.allowed        


    def addVlan_Nexus(self, x, allowed):
        self.allowed = allowed
        for key in list(self.switch1_twan_appliance.keys()):
            if key == x:
                self.switch1_interf = self.switch1_twan_appliance[key]
        #self.step.genStep(" Following Appliance and Switch1. ")
        self.step.genInfo(" Appliance interface = %s " % x)
        self.step.genInfo(" Switch1 interface = %s " % self.switch1_interf)     
    
        self.vr_names = self.wan_switch1
        if len(self.vr_names) > 0:
            self.vrs = createSpecificVRInfo(self.vr_names)   
        time.sleep(10)                
        self.vrs[0]['vr_sess'].flush()
    
        self.vrs[0]['vr_sess'].execute("config t\n")
        self.vrs[0]['vr_sess'].execute("interface %s\n" % self.switch1_interf)
        self.vrs[0]['vr_sess'].execute("interface %s\n" % self.switch1_interf)
        self.newLine = self.allowed+','+self.vlan_number
        self.vrs[0]['vr_sess'].execute(self.newLine)
        self.vrs[0]['vr_sess'].execute("\n")
        self.vrs[0]['vr_sess'].execute(self.newLine)
        self.vrs[0]['vr_sess'].execute("\n")
        self.vrs[0]['vr_sess'].execute(self.newLine)
        self.vrs[0]['vr_sess'].execute("\n")
        self.vrs[0]['vr_sess'].close()
        time.sleep(15)

        self.vr_names = self.wan_switch1
        if len(self.vr_names) > 0:
            self.vrs = createSpecificVRInfo(self.vr_names)   
        time.sleep(10)                
        self.vrs[0]['vr_sess'].flush()
        
        for y1 in range(5):
            self.vrs[0]['vr_sess'].flush()
            self.step.genInfo(" loop y1 = %s" % y1)
            self.step.genInfo(" switch1_interf = %s" % self.switch1_interf)
            self.switchInfo = self.vrs[0]['vr_sess'].execute("sh run interface %s\n" % self.switch1_interf)
            self.step.genInfo(self.switchInfo)
            self.switchInfo = self.switchInfo.split('\n')
            self.step.genInfo(" ========================== ")
            self.step.genInfo(self.switchInfo)
            self.step.genInfo(" ========================== ")
            if len(self.switchInfo) > 5:
                break           
        self.vrs[0]['vr_sess'].close()
        self.switchOut1 = self.switchInfo2[self.index::]
        self.step.genInfo(self.switchOut1)
        for y3 in self.switchOut1:
            self.m1 = re.search('trunk allowed vlan', y3)
            if self.m1 != None:
                self.gotit = y3
                self.m2 = re.search(r'2200',self.gotit)
                if self.m2 != None:
                    self.step.genInfo(" Succeed to ADD vlan 2200. ")
                    return True
                else:
                    return False                




        
        
    def deleteVlan_Nexus(self, x, allowed):
        self.allowed = allowed
        
        for key in list(self.switch1_twan_appliance.keys()):
            if key == x:
                self.switch1_interf = self.switch1_twan_appliance[key]
        #self.step.genStep(" Following Appliance and Switch1. ")
        self.step.genInfo(" Appliance interface = %s " % x)
        self.step.genInfo(" Switch1 interface = %s " % self.switch1_interf)     
    
        self.vr_names = self.wan_switch1
        if len(self.vr_names) > 0:
            self.vrs = createSpecificVRInfo(self.vr_names)   
        time.sleep(10)                
        self.vrs[0]['vr_sess'].flush()   
        self.vrs[0]['vr_sess'].execute("config t\n")
        self.vrs[0]['vr_sess'].execute("interface %s\n" % self.switch1_interf)       
        self.vrs[0]['vr_sess'].execute(self.allowed)
        self.vrs[0]['vr_sess'].execute(self.allowed)
        self.vrs[0]['vr_sess'].execute("\n")
        self.vrs[0]['vr_sess'].execute("no interface vlan2200\n")
        self.vrs[0]['vr_sess'].execute("no interface vlan2200\n")
        self.vrs[0]['vr_sess'].execute("no vlan 2200\n")
        self.vrs[0]['vr_sess'].execute("no vlan 2200\n")
        self.vrs[0]['vr_sess'].close()    
        
        #####################################################
        self.vr_names = self.wan_switch1
        if len(self.vr_names) > 0:
            self.vrs = createSpecificVRInfo(self.vr_names)           
        
        for y1 in range(5):
            self.vrs[0]['vr_sess'].flush()
            self.step.genInfo(" loop y1 = %s" % y1)
            self.step.genInfo(" switch1_interf = %s" % self.switch1_interf)
            self.switchInfo = self.vrs[0]['vr_sess'].execute("sh run interface %s\n" % self.switch1_interf)
            self.step.genInfo(self.switchInfo)
            self.switchInfo = self.switchInfo.split('\n')
            self.step.genInfo(" ========================== ")
            self.step.genInfo(self.switchInfo)
            self.step.genInfo(" ========================== ")
            if len(self.switchInfo) > 5:
                break   
                                            
        self.switchInfo2 = [b1.strip('\r') for b1 in self.switchInfo]
        self.step.genInfo(list(self.switchInfo2))
        self.step.genInfo(" ========================== ")
        self.vrs[0]['vr_sess'].close()         
                 
        m1 = re.search('eth', self.switch1_interf)
        if m1 != None:
            self.getSlotPort = self.switch1_interf.strip('eth')
            self.find = "interface Ethernet"+self.getSlotPort
            for y2 in self.switchInfo2:
                if y2 == self.find:
                    self.index = self.switchInfo2.index(y2)
        self.switchOut1 = self.switchInfo2[self.index::]
        self.step.genInfo(self.switchOut1)
        for y3 in self.switchOut1:
            self.m1 = re.search('trunk allowed vlan', y3)
            if self.m1 != None:
                self.allowedAfterDeleted = y3
        self.step.genInfo(" ======================= ")
        self.step.genInfo("origin allowed      = %s" % self.allowed) 
        self.step.genInfo("allowedAfterDeleted = %s" % self.allowedAfterDeleted)

        if self.allowedAfterDeleted == self.allowed:
            self.step.genInfo(" After deleted vlan match original vlan. ")
        else:
            raise AssertionError(" Deleted vlan not match original vlan.")
            


    def clean_flows(self):
        clean1 = {
            "spIds": [
                    0
                ]
            }
        for a1 in range(3):
            appliancePostBySp(RestURL.FLOWSRESET, clean1, self.sps[0])
            appliancePostBySp(RestURL.FLOWSRESET, clean1, self.sps[1])            
            time.sleep(5)

                        

    def delete_appliance_staticRoute_to_tg2(self):
        self.step.genStep(" Delete appliance static route to tg2. ")
        
        data1 = { }
        
        ret = appliancePostBySp(RestURL.STATIC_ROUTE_VRF, data1, self.sps[0])    

        intout = applianceGetBySp(RestURL.STATIC_ROUTE_VRF, self.sps[0])       

        self.step.genInfo(intout)
        if len(intout) == 0:
            self.step.genInfo(" no static route. ")   
        else:
            raise AssertionError(" can not delete static route. ")   


    def add_arista_static_route(self, interf):
        rtra, ipa, nha = self.get_rtr_ip_nexthop(interf)    
        self.step.genInfo("ip route %s %s \n" % (self.tg1_ipa_24, ipa))
  
        for a1 in range(2):
            self.vr_names_tlan0 = self.lan_switch1
            if len(self.vr_names_tlan0) > 0:
                self.vrs_tlan0 = createSpecificVRInfo_1(self.vr_names_tlan0)   
            time.sleep(15)  
                
            self.vrs_tlan0[0]['vr_sess'].flush() 
            self.vrs_tlan0[0]['vr_sess'].execute("enable \n")
            self.vrs_tlan0[0]['vr_sess'].execute("config t \n")  
            # no ip route <redacted-ip> 255.255.255.0 <redacted-ip> 
               
            self.vrs_tlan0[0]['vr_sess'].execute("ip route %s %s \n" % (self.tg1_ipa_24, ipa))
            self.vrs_tlan0[0]['vr_sess'].execute("ip route %s %s \n" % (self.tg1_ipa_24, ipa))
            self.vrs_tlan0[0]['vr_sess'].execute("ip route %s %s \n" % (self.tg1_ipa_24, ipa))
            self.vrs_tlan0[0]['vr_sess'].close()
            time.sleep(5)


    def delete_arista_static_route(self, interf):
        rtra, ipa, nha = self.get_rtr_ip_nexthop(interf)    
        self.step.genInfo("no ip route %s %s \n" % (self.tg1_ipa_24, ipa))    
        for a1 in range(2):
            self.vr_names_tlan0 = self.lan_switch1
            if len(self.vr_names_tlan0) > 0:
                self.vrs_tlan0 = createSpecificVRInfo_1(self.vr_names_tlan0)   
            time.sleep(15)  
                
            self.vrs_tlan0[0]['vr_sess'].flush() 
            self.vrs_tlan0[0]['vr_sess'].execute("enable \n")
            self.vrs_tlan0[0]['vr_sess'].execute("config t \n")  
            # no ip route <redacted-ip> 255.255.255.0 <redacted-ip> 
                
            self.vrs_tlan0[0]['vr_sess'].execute("no ip route %s %s \n" % (self.tg1_ipa_24, ipa))
            self.vrs_tlan0[0]['vr_sess'].execute("no ip route %s %s \n" % (self.tg1_ipa_24, ipa))
            self.vrs_tlan0[0]['vr_sess'].close()
            time.sleep(5)    


    def getOriginalVlan_Arista(self, interf):
        self.step.genStep(" Get tlan %s original allowed vlan in arista." % interf)
        for key in list(self.switch2_tlan_appliance.keys()):
            if key == interf:
                self.switch2_interf = self.switch2_tlan_appliance[key]
        #self.step.genStep(" Following Appliance and Switch2. ")
        self.step.genInfo(" Appliance interface = %s" % interf)
        self.step.genInfo(" Switch2 interface = %s " % self.switch2_interf)        

        self.vr_names_tlan0 = self.lan_switch1
        if len(self.vr_names_tlan0) > 0:
            self.vrs_tlan0 = createSpecificVRInfo_1(self.vr_names_tlan0)   
        time.sleep(15)  
            
        self.vrs_tlan0[0]['vr_sess'].flush()


        for y1 in range(5):
            self.vrs_tlan0[0]['vr_sess'].flush()
            #self.step.genInfo(" loop y1 = %s" % y1)
            self.step.genInfo(" switch2_interf = %s" % self.switch2_interf)
            #self.wanvrs_0['vr_sess'].flush()
            self.switchInfo = self.vrs_tlan0[0]['vr_sess'].execute("sh run interface %s\n" % self.switch2_interf)
            self.step.genInfo(self.switchInfo)
            self.switchInfo = self.switchInfo.split('\n')
            self.step.genInfo(" ========================== ")
            self.step.genInfo(self.switchInfo)
            self.step.genInfo(" ========================== ")
            if len(self.switchInfo) > 4:
                break   
                                            
        self.switchInfo2 = [b1.strip('\r') for b1 in self.switchInfo]
        self.step.genInfo(list(self.switchInfo2))
        self.step.genInfo(" ========================== ")
                                       
        m1 = re.search('eth', self.switch2_interf)
        if m1 != None:
            self.getSlotPort = self.switch2_interf.strip('eth')
            self.find = "interface Ethernet"+self.getSlotPort
            for y2 in self.switchInfo2:
                if y2 == self.find:
                    self.index = self.switchInfo2.index(y2)
        self.switchOut1 = self.switchInfo2[self.index::]
        self.step.genInfo(self.switchOut1)
        for y3 in self.switchOut1:
            self.m1 = re.search('trunk allowed vlan', y3)
            if self.m1 != None:
                self.allowed = y3
        self.step.genInfo(" ======================= ")
        self.step.genInfo("origin allowed = %s" % self.allowed)          
        return self.allowed        

    
    def tlan_add_tg2_vlan(self, interf):
        self.step.genStep(" Get tlan original allowed and add tg2 vlan in the allowed vlan in L3 switch. ")
        for key in list(self.switch2_tlan_appliance.keys()):
            if key == interf:
                self.switch2_interf = self.switch2_tlan_appliance[key]
        #self.step.genStep(" Following Appliance and Switch2. ")
        self.step.genInfo(" Appliance interface = %s" % interf)
        self.step.genInfo(" Switch2 interface = %s " % self.switch2_interf)        

        self.vr_names_tlan0 = self.lan_switch1
        if len(self.vr_names_tlan0) > 0:
            self.vrs_tlan0 = createSpecificVRInfo_1(self.vr_names_tlan0)   
        time.sleep(15)  
            
        self.vrs_tlan0[0]['vr_sess'].flush()


        for y1 in range(5):
            self.vrs_tlan0[0]['vr_sess'].flush()
            #self.step.genInfo(" loop y1 = %s" % y1)
            self.step.genInfo(" switch2_interf = %s" % self.switch2_interf)
            #self.wanvrs_0['vr_sess'].flush()
            self.switchInfo = self.vrs_tlan0[0]['vr_sess'].execute("sh run interface %s\n" % self.switch2_interf)
            self.step.genInfo(self.switchInfo)
            self.switchInfo = self.switchInfo.split('\n')
            self.step.genInfo(" ========================== ")
            self.step.genInfo(self.switchInfo)
            self.step.genInfo(" ========================== ")
            if len(self.switchInfo) > 4:
                break   
                                            
        self.switchInfo2 = [b1.strip('\r') for b1 in self.switchInfo]
        self.step.genInfo(list(self.switchInfo2))
        self.step.genInfo(" ========================== ")
                                       
        m1 = re.search('eth', self.switch2_interf)
        if m1 != None:
            self.getSlotPort = self.switch2_interf.strip('eth')
            self.find = "interface Ethernet"+self.getSlotPort
            for y2 in self.switchInfo2:
                if y2 == self.find:
                    self.index = self.switchInfo2.index(y2)
        self.switchOut1 = self.switchInfo2[self.index::]
        self.step.genInfo(self.switchOut1)
        for y3 in self.switchOut1:
            self.m1 = re.search('trunk allowed vlan', y3)
            if self.m1 != None:
                self.allowed = y3
        self.step.genInfo(" ======================= ")
        self.step.genInfo("origin allowed = %s" % self.allowed)                
        
        ##############################################################
        # Add tg2 vlan in tlan allowed vlan L3 Switch
        self.step.genStep(" Add tg2 vlan to %s allowed vlan." % interf)
        self.newallowed = self.allowed + ', ' + self.tg2_VlanOn_L3Switchlan
        self.step.genInfo(" tlan newallowed = %s" % self.newallowed)
        self.vrs_tlan0[0]['vr_sess'].close()
        
        for a1 in range(2):
            self.vr_names_tlan0 = self.lan_switch1
            if len(self.vr_names_tlan0) > 0:
                self.vrs_tlan0 = createSpecificVRInfo_1(self.vr_names_tlan0)   
            time.sleep(15)  
                
            self.vrs_tlan0[0]['vr_sess'].flush() 
            self.vrs_tlan0[0]['vr_sess'].execute("enable \n")
            self.vrs_tlan0[0]['vr_sess'].execute("config t \n")   
            self.vrs_tlan0[0]['vr_sess'].execute("interface %s\n" % self.switch2_interf)
            self.vrs_tlan0[0]['vr_sess'].execute("interface %s\n" % self.switch2_interf)
            self.vrs_tlan0[0]['vr_sess'].execute("%s \n" % self.newallowed) 
            self.vrs_tlan0[0]['vr_sess'].execute("%s \n" % self.newallowed)
            self.vrs_tlan0[0]['vr_sess'].close()
            time.sleep(5)
            
        
        
        
        ###################################################
        # get tlan native vlan number 
        for y4 in self.switchOut1:
            #self.step.genInfo(" y4 = %s " % y4)
            self.m10 = re.search('trunk native vlan', y4)
            if self.m10 != None:
                #self.step.genInfo(" in first if ")
                #self.step.genInfo(self.m10.group())
                self.m20 = re.search('\d+', y4)
                if self.m20 != None:
                    #self.step.genInfo(" in 2nd if ")
                    self.tlan_vlanOn_L3Switch = self.m20.group()
                    
            #else:
            #    self.step.genInfo(" not match first if ")
        self.step.genInfo(" tlan native vlan number = %s" % self.tlan_vlanOn_L3Switch)
        #self.vrs_tlan0[0]['vr_sess'].close()         
        return self.allowed, self.tlan_vlanOn_L3Switch


    def tg2_add_lan_cisco3850_5_port_vlan(self,tlan_vlan):
        ###########################################################
        # Add tg2 allowed vlan with under test port vlan and 
        # add under test port allowed vlan with tg2 vlan
        for key in list(self.cisco3850_5_port_origin_config_dic1.keys()):
            if key == tlan_vlan:
                self.origin_all = self.cisco3850_5_port_origin_config_dic1[key]
                
        for a1 in self.origin_all:
            self.m1 = re.search('allowed', a1)
            if self.m1 != None:
                self.originAllowed = a1
            self.m10 = re.search('allowed vlan (.*)', a1)
            if self.m10 != None:
                self.originAllowed_vlan = self.m10.group(1)
                
        self.step.genInfo(" under test port origin allowed whole vlan= %s" % self.originAllowed)   
        self.step.genInfo(" under test port origin allowed vlan number = %s" % self.originAllowed_vlan)

        for a2 in self.cisco3850_5_tg_port_origin_config:
            self.m2 = re.search('allowed', a2)
            if self.m2 != None:
                self.tg2_originAllowed = a2     
                
        self.new_undertest_allowed = self.originAllowed+','+self.tg2_vlanNum_L3Switch   
        self.step.genInfo("new_undertest_allowed = %s" % self.new_undertest_allowed) 
        self.new_tg2_allowed = self.tg2_originAllowed+','+self.originAllowed_vlan
        self.step.genInfo("new_tg2_allowed = %s" % self.new_tg2_allowed)
        self.step.genInfo("  origin_all = %s" % self.origin_all)        
        
        for y1 in range(2):
            self.vr_names_tlan0 = self.lan_switch3
            if len(self.vr_names_tlan0) > 0:
                self.vrs_tlan0 = createSpecificVRInfo(self.vr_names_tlan0)   
                time.sleep(15)  
        
            self.vrs_tlan0[0]['vr_sess'].flush()
            self.switchInfo1 = self.vrs_tlan0[0]['vr_sess'].execute("config t\n")
            self.step.genInfo("interface %s\n" % self.origin_all[0])
            self.vrs_tlan0[0]['vr_sess'].execute("interface %s\n" % self.origin_all[0])
            self.step.genInfo("%s\n" % self.new_undertest_allowed)
            self.vrs_tlan0[0]['vr_sess'].execute("%s\n" % self.new_undertest_allowed)
            self.vrs_tlan0[0]['vr_sess'].close()
        
                
        for y1 in range(2):
            self.vr_names_tlan0 = self.lan_switch3
            if len(self.vr_names_tlan0) > 0:
                self.vrs_tlan0 = createSpecificVRInfo(self.vr_names_tlan0)   
                time.sleep(15)  
        
            self.vrs_tlan0[0]['vr_sess'].flush()
            self.switchInfo1 = self.vrs_tlan0[0]['vr_sess'].execute("config t\n")
            self.step.genInfo("interface %s\n" % self.cisco3850_5_tg_port_origin_config[0])
            self.vrs_tlan0[0]['vr_sess'].execute("interface %s\n" % self.cisco3850_5_tg_port_origin_config[0])
            self.step.genInfo("%s\n" % self.new_tg2_allowed)
            self.vrs_tlan0[0]['vr_sess'].execute("%s\n" % self.new_tg2_allowed)
            self.vrs_tlan0[0]['vr_sess'].close()                                       
        

    def lan_cisco3850_5_port_origin(self, interf):
        for key in list(self.cisco3850_5_port_origin_config_dic1.keys()):
            if key == interf:
                self.origin_all = self.cisco3850_5_port_origin_config_dic1[key]
        
                
        for a1 in self.origin_all:
            self.m1 = re.search('allowed', a1)
            if self.m1 != None:
                self.originAllowed = a1
            self.m10 = re.search('allowed vlan (.*)', a1)
            if self.m10 != None:
                self.originAllowed_vlan = self.m10.group(1)
                
        self.step.genInfo(" under test port origin allowed whole vlan= %s" % self.originAllowed) 
        for y1 in range(2):
            self.vr_names_tlan0 = self.lan_switch3
            if len(self.vr_names_tlan0) > 0:
                self.vrs_tlan0 = createSpecificVRInfo(self.vr_names_tlan0)   
                time.sleep(15)  
        
            self.vrs_tlan0[0]['vr_sess'].flush()
            self.switchInfo1 = self.vrs_tlan0[0]['vr_sess'].execute("config t\n")
            self.step.genInfo("interface %s\n" % self.origin_all[0])
            self.vrs_tlan0[0]['vr_sess'].execute("interface %s\n" % self.origin_all[0])
            self.step.genInfo("%s\n" % self.originAllowed)
            self.vrs_tlan0[0]['vr_sess'].execute("%s\n" % self.originAllowed)
            self.vrs_tlan0[0]['vr_sess'].close()


    def lan_cisco3850_5_port_origin_no_link_aggregation(self, interf):
        for key in list(self.cisco3850_5_port_origin_config_dic1.keys()):
            if key == interf:
                self.origin_all = self.cisco3850_5_port_origin_config_dic1[key]
        
        for y1 in range(2):
            self.vr_names_tlan0 = self.lan_switch3
            if len(self.vr_names_tlan0) > 0:
                self.vrs_tlan0 = createSpecificVRInfo(self.vr_names_tlan0)   
                time.sleep(15)  
        
            self.vrs_tlan0[0]['vr_sess'].flush()
            self.switchInfo1 = self.vrs_tlan0[0]['vr_sess'].execute("config t\n")
            self.step.genInfo("interface %s\n" % self.origin_all[0])
            self.vrs_tlan0[0]['vr_sess'].execute("interface %s\n" % self.origin_all[0])
            
            self.step.genInfo("no channel-group\n")
            self.vrs_tlan0[0]['vr_sess'].execute("no channel-group\n")
            self.vrs_tlan0[0]['vr_sess'].execute("no channel-group\n")
            
            
            self.step.genInfo("no channel-group\n")
            self.vrs_tlan0[0]['vr_sess'].execute("no channel-group\n")
            self.vrs_tlan0[0]['vr_sess'].execute("no channel-group\n")
            self.step.genInfo("no switchport\n")
            self.vrs_tlan0[0]['vr_sess'].execute("no switchport\n")
            self.vrs_tlan0[0]['vr_sess'].execute("no switchport\n")
            for a1 in self.origin_all[1::]:
                self.step.genInfo("%s\n" % a1)
                self.vrs_tlan0[0]['vr_sess'].execute("%s\n" % a1)
                self.vrs_tlan0[0]['vr_sess'].execute("%s\n" % a1)
                self.vrs_tlan0[0]['vr_sess'].execute("%s\n" % a1)  
                time.sleep(5)
            self.step.genInfo("no shut")
            self.vrs_tlan0[0]['vr_sess'].execute("no shut\n")    
            time.sleep(5)
            self.vrs_tlan0[0]['vr_sess'].execute("no shut\n")             
            self.vrs_tlan0[0]['vr_sess'].close()



    def wan_cisco3850_4_port_origin_no_link_aggregation(self, interf):
        for key in list(self.cisco3850_4_port_origin_config_dic1.keys()):
            if key == interf:
                self.origin_all = self.cisco3850_4_port_origin_config_dic1[key]
        self.step.genInfo("origin_all = %s" % self.origin_all)        
                
        for y1 in range(2):
            self.vr_names_tlan0 = self.wan_switch3
            if len(self.vr_names_tlan0) > 0:
                self.vrs_tlan0 = createSpecificVRInfo(self.vr_names_tlan0)   
                time.sleep(15)  
        
            self.vrs_tlan0[0]['vr_sess'].flush()
            self.switchInfo1 = self.vrs_tlan0[0]['vr_sess'].execute("config t\n")
            self.step.genInfo("interface %s\n" % self.origin_all[0])
            self.vrs_tlan0[0]['vr_sess'].execute("interface %s\n" % self.origin_all[0])
            self.step.genInfo("no channel-group\n")
            self.vrs_tlan0[0]['vr_sess'].execute("no channel-group\n")
            self.vrs_tlan0[0]['vr_sess'].execute("no channel-group\n")
            self.step.genInfo("no switchport\n")
            self.vrs_tlan0[0]['vr_sess'].execute("no switchport\n")
            self.vrs_tlan0[0]['vr_sess'].execute("no switchport\n")
            for a1 in self.origin_all[1::]:
                self.step.genInfo("%s\n" % a1)
                self.vrs_tlan0[0]['vr_sess'].execute("%s\n" % a1)
                self.vrs_tlan0[0]['vr_sess'].execute("%s\n" % a1)
                self.vrs_tlan0[0]['vr_sess'].execute("%s\n" % a1)
                time.sleep(5)
            self.step.genInfo("no shut")
            self.vrs_tlan0[0]['vr_sess'].execute("no shut\n")
            time.sleep(5)
            self.vrs_tlan0[0]['vr_sess'].execute("no shut\n")
            self.vrs_tlan0[0]['vr_sess'].close()                    


                    
                    
    def wan_cisco3850_4_port_origin(self, interf):
        for key in list(self.cisco3850_4_port_origin_config_dic1.keys()):
            if key == interf:
                self.origin_all = self.cisco3850_4_port_origin_config_dic1[key]
                
        self.step.genInfo(" wan_cisco3850_4_port_origin origin_all = %s" % self.origin_all)        
        
        for a1 in self.origin_all:
            self.m1 = re.search('allowed', a1)
            if self.m1 != None:
                self.originAllowed = a1
            self.m10 = re.search('allowed vlan (.*)', a1)
            if self.m10 != None:
                self.originAllowed_vlan = self.m10.group(1)
                
        self.step.genInfo(" under test port origin allowed whole vlan= %s" % self.originAllowed) 
        for y1 in range(2):
            self.vr_names_tlan0 = self.wan_switch3
            if len(self.vr_names_tlan0) > 0:
                self.vrs_tlan0 = createSpecificVRInfo(self.vr_names_tlan0)   
                time.sleep(15)  
        
            self.vrs_tlan0[0]['vr_sess'].flush()
            self.switchInfo1 = self.vrs_tlan0[0]['vr_sess'].execute("config t\n")
            self.step.genInfo("interface %s\n" % self.origin_all[0])
            self.vrs_tlan0[0]['vr_sess'].execute("interface %s\n" % self.origin_all[0])
            self.step.genInfo("%s\n" % self.originAllowed)
            self.vrs_tlan0[0]['vr_sess'].execute("%s\n" % self.originAllowed)
            self.vrs_tlan0[0]['vr_sess'].close()                    
                    
                    

    def tg2_delete_lan_cisco3850_5_port_vlan(self,tlan_vlan):
        ###########################################################
        # Add tg2 allowed vlan with under test port vlan and 
        # add under test port allowed vlan with tg2 vlan
        for key in list(self.cisco3850_5_port_origin_config_dic1.keys()):
            if key == tlan_vlan:
                self.origin_all = self.cisco3850_5_port_origin_config_dic1[key]
                
        for a1 in self.origin_all:
            self.m1 = re.search('allowed', a1)
            if self.m1 != None:
                self.originAllowed = a1
            self.m10 = re.search('allowed vlan (.*)', a1)
            if self.m10 != None:
                self.originAllowed_vlan = self.m10.group(1)
                
        self.step.genInfo(" under test port origin allowed whole vlan= %s" % self.originAllowed)   
        self.step.genInfo(" under test port origin allowed vlan number = %s" % self.originAllowed_vlan)
        self.step.genInfo("  origin_all = %s" % self.origin_all)

        for y1 in range(2):
            self.vr_names_tlan0 = self.lan_switch3
            if len(self.vr_names_tlan0) > 0:
                self.vrs_tlan0 = createSpecificVRInfo(self.vr_names_tlan0)   
                time.sleep(15)  
        
            self.vrs_tlan0[0]['vr_sess'].flush()
            self.switchInfo1 = self.vrs_tlan0[0]['vr_sess'].execute("config t\n")
            self.step.genInfo("interface %s\n" % self.origin_all[0])
            self.vrs_tlan0[0]['vr_sess'].execute("interface %s\n" % self.origin_all[0])
            self.step.genInfo("%s\n" % self.originAllowed)
            self.vrs_tlan0[0]['vr_sess'].execute("%s\n" % self.originAllowed)
            self.vrs_tlan0[0]['vr_sess'].close()
        
                
        for y1 in range(2):
            self.vr_names_tlan0 = self.lan_switch3
            if len(self.vr_names_tlan0) > 0:
                self.vrs_tlan0 = createSpecificVRInfo(self.vr_names_tlan0)   
                time.sleep(15)  
        
            self.vrs_tlan0[0]['vr_sess'].flush()
            self.switchInfo1 = self.vrs_tlan0[0]['vr_sess'].execute("config t\n")
            self.step.genInfo("interface %s\n" % self.cisco3850_5_tg_port_origin_config[0])
            self.vrs_tlan0[0]['vr_sess'].execute("interface %s\n" % self.cisco3850_5_tg_port_origin_config[0])
            self.step.genInfo("%s\n" % self.cisco3850_5_tg_port_origin_config[5])
            self.vrs_tlan0[0]['vr_sess'].execute("%s\n" % self.cisco3850_5_tg_port_origin_config[5])
            self.vrs_tlan0[0]['vr_sess'].close()                                       
        

        
        
    def tg2_add_tlan_vlan(self, tlan_vlan):
        ###########################################################
        # Get tg2 original allowed vlan in L3 switch
        
        
        #self.vrs_tlan0[0]['vr_sess'].close()
        #x = "tlan0"
        self.tlan_vlanOn_L3Switch = tlan_vlan
        self.vr_names_tlan0 = self.lan_switch1
        if len(self.vr_names_tlan0) > 0:
            self.vrs_tlan0 = createSpecificVRInfo_1(self.vr_names_tlan0)   
        time.sleep(15)  
            
        self.vrs_tlan0[0]['vr_sess'].flush() 
        self.vrs_tlan0[0]['vr_sess'].execute("enable \n")        
        
                  
        for y1 in range(5):
            self.vrs_tlan0[0]['vr_sess'].flush()
            self.step.genInfo(" loop y1 = %s" % y1)
            self.step.genInfo(" tg2_interfOn_L3Switch = %s" % self.tg2_interfOn_L3Switch)
            #self.wanvrs_0['vr_sess'].flush()
            self.switchInfo1 = self.vrs_tlan0[0]['vr_sess'].execute("sh run interface %s\n" % self.tg2_interfOn_L3Switch)
            self.step.genInfo(self.switchInfo1)
            self.switchInfo1 = self.switchInfo1.split('\n')
            self.step.genInfo(" ========= switchInfo1 ========== ")
            self.step.genInfo(self.switchInfo1)
            self.step.genInfo(" ========= switchInfo1 end=========== ")
            if len(self.switchInfo1) > 4:
                break   
                                            
        self.switchInfo3 = [b1.strip('\r') for b1 in self.switchInfo1]
        self.step.genInfo(" === switchInfo3 ==== ")
        self.step.genInfo(list(self.switchInfo3))
        self.step.genInfo(" ========================== ")
                                       
        m1 = re.search('eth', self.tg2_interfOn_L3Switch)
        if m1 != None:
            self.getSlotPort = self.tg2_interfOn_L3Switch.strip('eth')
            self.find = "interface Ethernet"+self.getSlotPort
            self.step.genInfo(" =========== find ========== ")
            self.step.genInfo(self.find)
            self.step.genInfo(" =========== find end =========== ")
            for y2 in self.switchInfo3:
                self.step.genInfo(y2)
                if y2 == self.find:
                    self.index = self.switchInfo3.index(y2)
                    
        self.switchOut2 = self.switchInfo3[self.index::]
        self.step.genInfo(" === following is switchOut2 === ")
        self.step.genInfo(self.switchOut2)
        for y4 in self.switchOut2:
            self.m1 = re.search('trunk allowed vlan', y4)
            if self.m1 != None:
                self.allowed_tg2= y4
        self.step.genInfo(" ======================= ")
        self.step.genInfo("tg2 origin allowed = %s" % self.allowed_tg2) 
        
        
        ##############################################################
        # Add tlan vlan in L3 Switch      
        self.step.genStep(" Add %s vlan to tg2 allowed vlan." % tlan_vlan)   

        self.newallowed_tg2 = self.allowed_tg2 + ', ' + self.tlan_vlanOn_L3Switch
        self.step.genInfo(" newallowed_tg2 = %s" % self.newallowed_tg2)
        self.vrs_tlan0[0]['vr_sess'].close()
        
        for a1 in range(2):
            self.vr_names_tlan0 = self.lan_switch1
            if len(self.vr_names_tlan0) > 0:
                self.vrs_tlan0 = createSpecificVRInfo_1(self.vr_names_tlan0)   
            time.sleep(15)  
            
            self.vrs_tlan0[0]['vr_sess'].flush() 
            self.vrs_tlan0[0]['vr_sess'].execute("enable \n")
            self.vrs_tlan0[0]['vr_sess'].execute("config t \n")   
            self.vrs_tlan0[0]['vr_sess'].execute("interface %s\n" % self.tg2_interfOn_L3Switch)  
            self.vrs_tlan0[0]['vr_sess'].execute("interface %s\n" % self.tg2_interfOn_L3Switch)
            self.vrs_tlan0[0]['vr_sess'].execute("%s \n" % self.newallowed_tg2)   
            self.vrs_tlan0[0]['vr_sess'].execute("%s \n" % self.newallowed_tg2)
            self.vrs_tlan0[0]['vr_sess'].close()  
            
        return self.allowed_tg2
        
        
    def tlan_delete_tg2_vlan(self, interf, origin_allowed):
        # delete arista eth16 which is direct connect to exclp-25g-2 tlan0
        for key in list(self.switch2_tlan_appliance.keys()):
            if key == interf:
                self.theInterface = self.switch2_tlan_appliance[key]
                
        self.step.genInfo(" arista = %s" % self.switch2_tlan_appliance)       
        self.step.genInfo(" theInterface = %s" % self.theInterface)        
        self.step.genInfo(" origin_allowed = %s" % origin_allowed)        
        
        for a1 in range(2):
            self.vr_names_tlan0 = self.lan_switch1
            if len(self.vr_names_tlan0) > 0:
                self.vrs_tlan0 = createSpecificVRInfo_1(self.vr_names_tlan0)   
            time.sleep(15)  
            
            self.vrs_tlan0[0]['vr_sess'].flush() 
            self.r1 = self.vrs_tlan0[0]['vr_sess'].execute("enable \n")        
            self.step.genInfo("r1 = %s" % self.r1)
            self.r1 = self.vrs_tlan0[0]['vr_sess'].execute("config t \n")
            self.step.genInfo("r1 = %s" % self.r1)
            self.r1 = self.vrs_tlan0[0]['vr_sess'].execute("interface %s\n" % self.theInterface)
            self.step.genInfo("r1 = %s" % self.r1)
            self.r1 = self.vrs_tlan0[0]['vr_sess'].execute("interface %s\n" % self.theInterface)
            self.step.genInfo("r1 = %s" % self.r1)
            self.r1 = self.vrs_tlan0[0]['vr_sess'].execute("%s \n" % origin_allowed)
            self.step.genInfo("r1 = %s" % self.r1)
            self.r1 = self.vrs_tlan0[0]['vr_sess'].execute("%s \n" % origin_allowed)
            self.step.genInfo("r1 = %s" % self.r1)
            self.vrs_tlan0[0]['vr_sess'].close()
            time.sleep(5)
           

        self.vr_names_tlan0 = self.lan_switch1
        if len(self.vr_names_tlan0) > 0:
            self.vrs_tlan0 = createSpecificVRInfo_1(self.vr_names_tlan0)   
        time.sleep(15)  
            
        self.vrs_tlan0[0]['vr_sess'].flush()


        for y1 in range(5):
            self.vrs_tlan0[0]['vr_sess'].flush()
            self.step.genInfo(" loop y1 = %s" % y1)
            self.step.genInfo(" switch1_interf = %s" % self.theInterface)
            #self.wanvrs_0['vr_sess'].flush()
            self.switchInfo = self.vrs_tlan0[0]['vr_sess'].execute("sh run interface %s\n" % self.theInterface)
            self.step.genInfo(self.switchInfo)
            self.switchInfo = self.switchInfo.split('\n')
            self.step.genInfo(" ========================== ")
            self.step.genInfo(self.switchInfo)
            self.step.genInfo(" ========================== ")
            if len(self.switchInfo) > 4:
                break   
                                            
        self.switchInfo2 = [b1.strip('\r') for b1 in self.switchInfo]
        self.step.genInfo(list(self.switchInfo2))
        self.step.genInfo(" ========================== ")
                                       
        m1 = re.search('eth', self.theInterface)
        if m1 != None:
            self.getSlotPort = self.theInterface.strip('eth')
            self.find = "interface Ethernet"+self.getSlotPort
            for y2 in self.switchInfo2:
                if y2 == self.find:
                    self.index = self.switchInfo2.index(y2)
        self.switchOut1 = self.switchInfo2[self.index::]
        self.step.genInfo(self.switchOut1)
        for y3 in self.switchOut1:
            self.m1 = re.search('trunk allowed vlan', y3)
            if self.m1 != None:
                self.afterDelete_allowed = y3
        self.step.genInfo(" ======================= ")
        self.step.genInfo("tlan afterDelete_allowed = %s" % self.afterDelete_allowed)            
        self.vrs_tlan0[0]['vr_sess'].close()
        
        self.step.genInfo(" tlan original allowed   = %s" % origin_allowed)
        if self.afterDelete_allowed == origin_allowed:
            self.step.genInfo(" taln %s = After deleted is the same as original. " % self.theInterface)
        else:
            #self.step.genInfo(" not same. ")
            raise AssertionError(" Delete tg2 from tlan allowed vlan failed. ")
    

    def tg2_delete_tlan_vlan(self, allowed_tg2_origin):
        # delete arista eth39 which is direct connect tg2
        #x = "tlan0"
        #self.allowed_tg2 = "   switchport trunk allowed vlan 181"
        self.step.genInfo(" Before delete tg2 allowed vlan = %s " % allowed_tg2_origin)
        for a1 in range(2):
            self.vr_names_tlan0 = self.lan_switch1
            if len(self.vr_names_tlan0) > 0:
                self.vrs_tlan0 = createSpecificVRInfo_1(self.vr_names_tlan0)   
            time.sleep(15)  
            
            self.vrs_tlan0[0]['vr_sess'].flush() 
            self.vrs_tlan0[0]['vr_sess'].execute("enable \n")        
            self.vrs_tlan0[0]['vr_sess'].execute("config t \n")
            self.vrs_tlan0[0]['vr_sess'].execute("interface %s\n" % self.tg2_interfOn_L3Switch)
            self.vrs_tlan0[0]['vr_sess'].execute("interface %s\n" % self.tg2_interfOn_L3Switch)
            self.vrs_tlan0[0]['vr_sess'].execute("%s \n" % allowed_tg2_origin)
            self.vrs_tlan0[0]['vr_sess'].execute("%s \n" % allowed_tg2_origin)
        
            self.vrs_tlan0[0]['vr_sess'].close()
           

        self.vr_names_tlan0 = self.lan_switch1
        if len(self.vr_names_tlan0) > 0:
            self.vrs_tlan0 = createSpecificVRInfo_1(self.vr_names_tlan0)   
        time.sleep(15)  
            
        self.vrs_tlan0[0]['vr_sess'].flush()        
        self.vrs_tlan0[0]['vr_sess'].execute("enable \n")
        
 
        
        for y1 in range(5):
            self.vrs_tlan0[0]['vr_sess'].flush()
            self.step.genInfo(" loop y1 = %s" % y1)
            self.step.genInfo(" switch2_interf = %s" % self.tg2_interfOn_L3Switch)
            #self.wanvrs_0['vr_sess'].flush()
            self.switchInfo = self.vrs_tlan0[0]['vr_sess'].execute("sh run interface %s\n" % self.tg2_interfOn_L3Switch)
            self.step.genInfo(self.switchInfo)
            self.switchInfo = self.switchInfo.split('\n')
            self.step.genInfo(" ======== switchInfo ================ ")
            self.step.genInfo(self.switchInfo)
            self.step.genInfo(" ========= switchInfo end =============== ")
            if len(self.switchInfo) > 4:
                break   
                                            
        self.switchInfo2 = [b1.strip('\r') for b1 in self.switchInfo]
        self.step.genInfo(list(self.switchInfo2))
        self.step.genInfo(" ========================== ")
                                       
        m1 = re.search('eth', self.tg2_interfOn_L3Switch)
        if m1 != None:
            self.getSlotPort = self.tg2_interfOn_L3Switch.strip('eth')
            self.find = "interface Ethernet"+self.getSlotPort
            for y2 in self.switchInfo2:
                if y2 == self.find:
                    self.index = self.switchInfo2.index(y2)
        self.switchOut1 = self.switchInfo2[self.index::]
        self.step.genInfo(self.switchOut1)
        for y3 in self.switchOut1:
            self.m1 = re.search('trunk allowed vlan', y3)
            if self.m1 != None:
                self.afterDelete_allowed_tg2 = y3
        self.step.genInfo(" ======================= ")
        self.step.genInfo("tg2 afterDelete_allowed = %s" % self.afterDelete_allowed_tg2)            
        self.vrs_tlan0[0]['vr_sess'].close()
        #self.allowed_tg2_1 = "switchport trunk allowed vlan " + self.allowed_tg2
        self.step.genInfo(" allowed_tg2 = %s" % allowed_tg2_origin)
        if self.afterDelete_allowed_tg2 == allowed_tg2_origin:
            self.step.genInfo(" tg2 = After deleted is the same as original. " )
        else:
            raise AssertionError("  Deletion tlan vlan from tg2 allowed vlan failed. ")  
            
    def Find_BIO_ID(self, ol_name):
        labels = getGmsRestSession(GmsRestURL.GMS_OVERLAYS_CONFIG)
        self.step.genInfo(json.dumps(labels, indent=3))
        for bb in labels:
            for key in list(bb.keys()):
                if key == "name":
                    if bb[key] == ol_name:
                        idxnum = labels.index(bb)
                        self.step.genInfo(" idxnum = %s" % idxnum)
                        gotInfo = labels[idxnum]
                        self.step.genInfo(json.dumps(labels[idxnum], indent=4))
                        for key in list(gotInfo.keys()):
                            if key == "id":
                                bioID = gotInfo[key]
                                self.step.genInfo(" FOUND the BIO ID = %s " % bioID) 
                                return bioID
                            else:
                                self.step.genInfo(" Not find the BIO. ")

    def Check_Bonded_Tunnel(self):
        flag1 = 0
        for count in range(60):
            time.sleep(10)
            self.step.genInfo(" count number = %s" % count)
            self.r1 = self.spsessions[0].execute("show tunnel summary")
            m1 = re.search('bondedTunnel_\d+',self.r1)
            if m1 != None:
                self.step.genInfo(" Found bondedTunnel ")
                flag1 = 1
                break
            else:
                self.step.genInfo(" NOT find bondedTunnel ")
                flag1 = 0
        if flag1 == 0:
            raise AssertionError (" Can NOT find bondedTunnel, please check. ")
        else:
            self.step.genInfo(" Found bondedTunnel, check admin, operation status. ")

        flag1 = 0
        for c in range(60):
            #time.sleep(10)
            self.r1 = self.spsessions[0].execute("show tunnel summary")
            self.step.genInfo(self.r1)
            self.r2 = self.r1.split('\n')
            self.step.genInfo(self.r2)
            for b in self.r2:
                m10 = re.search('bondedTunnel_\d+ .*',b)
                if m10 != None:
                    self.step.genInfo(" ********** ")
                    self.step.genInfo(m10.group())
                    self.step.genInfo(" ********** ")
                    # admin is up
                    m2 = re.search('up',m10.group())
                    # OPeration is Up
                    m3 = re.search('Up',m10.group())
                    if m2 != None and m3 != None:
                        flag1 = 1
                        self.step.genInfo(" bondedTunnel is admin up and operation Up. ")
                        break
                    elif m2 == None or m3 == None:
                        self.step.genInfo(" bondedTunnel admin not up or operation not up , wait 10 seconds ")
                        time.sleep(10)

        if flag1 == 0:
            raise AssertionError(" bondedTunnel is down, never up after apply BIO. ")
        else:
            self.step.genInfo(" bondedTunnel admin and operation both are UP after apply BIO.")

    def Config_Overlay_With_LanPort_Drop(self,x):
        self.overlayName = "LanPortDrop"
        self.overlayName1 = "Overlay_LanPortDrop"

        self.step.genStep(" Get %s Interface Label ID" % self.A_interface_with_tg)
        self.lan_label_ID = getGmsRestSession(GmsRestURL.GMS_INTERFACELABELS_LAN)
        self.step.genInfo(" lan_label_ID = %s" % self.lan_label_ID)
        for key,value in self.lan_label_ID.items():
            for k1,v1 in value.items():
                if k1 == "name":
                    if v1 == "Voice":
                        self.voice_id = key
                        self.step.genInfo(" VOICE id = %s" % self.voice_id)
                        break

        self.step.genInfo("  == ** sp_names ** ==  ")
        self.step.genInfo(self.sp_names)
        self.step.genInfo("  == ** sp_names ** ==  ")

        self.step.genInfo("  == ** nepks_selected ** ==  ")
        self.step.genInfo(" nepks_selected = %s" % self.nepks_selected)
        self.step.genInfo("  == ** nepks_selected ** ==  ")

        self.step.genInfo("wan_labels = %s" % self.wan_labels)
        self.step.genStep(" Get MPLS1 Wan Interface Label ID")
        self.wan_label_ID = getGmsRestSession(GmsRestURL.GMS_INTERFACELABELS_WAN)
        self.step.genInfo(" wan_label_ID = %s" % self.wan_label_ID)
        for key,value in self.wan_label_ID.items():
            for k1,v1 in value.items():
                if k1 == "name":
                    if v1 == self.wan_labels[0]:
                        self.MPLS_id = key
                        self.step.genInfo(" MPLS1 id = %s" % self.MPLS_id)
                        break

        #############################################
        self.step.genStep(" DUT rtr, ip, nexthop ")
        rtra, ipa, nha = self.get_rtr_ip_nexthop(x)
        self.step.genInfo(" DUT rtra = %s, ipa = %s, nha = %s" % (rtra, ipa, nha))
        self.step.genStep(" Config DUT interface to have wan label to do overlay ")
        self.spsessions[0].execute("system router %s ip %s label %s" % (rtra,ipa,self.MPLS_id))
        time.sleep(5)
        #############################################
        self.step.genStep(" Config the other appliance MPLS1 on Wan Interface. ")
        self.spsessions[1].execute("system router %s ip %s label %s" % (self.appB_rtr,self.appB_ip,self.MPLS_id))
        #############################################
        self.testA_bioID = 0
        configedOverlay = getGmsRestSession(GmsRestURL.GMS_OVERLAYS_CONFIG)
        self.step.genInfo(" configedOverlay = %s" % configedOverlay)
        for a in configedOverlay:
            for key, value in a.items():
                if key == "name":
                    if value == self.overlayName:
                        for k1, v1 in a.items():
                            if k1 == "id":
                                self.testA_bioID = v1
                                break
        if self.testA_bioID != 0:
            self.step.genInfo(" %s exist id = %s" % (self.overlayName,self.testA_bioID))

        else:

            self.testA_bioID = 0
            configedOverlay = getGmsRestSession(GmsRestURL.GMS_OVERLAYS_CONFIG)
            self.step.genInfo(" configedOverlay = %s" % configedOverlay)
            for a in configedOverlay:
                for key, value in a.items():
                    if key == "name":
                        if value == self.overlayName:
                            for k1, v1 in a.items():
                                if k1 == "id":
                                    self.testA_bioID = v1
                                    break
            if self.testA_bioID != 0:
                self.step.genInfo(" %s exist id = %s" % (self.overlayName,self.testA_bioID))

            else:
                self.step.genInfo(" %s does NOT exist." % self.testA_bioID)
                self.step.genStep(" CREATE %s overlay " % self.overlayName)
                Overlay1 = {
                    "name": "%s" % self.overlayName,
                    "topology": {
                    "topologyType": 1,
                    "hubs": [],
                    "useRegions": False,
                    "externalHubs": []
                    },
                    #"match": {"overlayAcl":value_acl},
                    "match": {"interfaceLabel":"%s" % self.voice_id},
                    #"match": {"acl": "anyacl"},
                    "brownoutThresholds": {
                    "loss": 0,
                    "latency": 0,
                    "jitter": 0
                    },
                    "wanPorts": {
                    "primary": [
                    "%s" % self.MPLS_id
                    ],
                    "secondary": [],
                    "backup": [],
                    "multiCrossConnect": {}
                    },
                    "bondingPolicy": 2,
                    "useBackupOnBrownout": False,
                    "pathLoading": 3,
                    "minFecPercentage": 2,
                    "maxFecPercentage": 20,
                    "disqualifyBehavior": 1,
                    "linkReorderFrequency": 2,
                    "minPOCWait": 5,
                    "maxPOCWait": 100,
                    "fecWaitTime": 80,
                    "useSecondaryOnBrownout": False,
                    "wanLabelMap": {
                    "1": {
                    "priority": 0,
                    "cost": 0,
                    "boundaryBehavior": 1
                    }
                    },
                    "trafficClass": "1",
                    "tunnelUsagePolicy": {
                    "1": {
                    "condition": 1,
                    "links": [
                    "1-1"
                    ]
                    },
                    "2": {
                    "condition": 2,
                    "links": [
                    "1-1"
                    ]
                    }
                    },
                    "boostTraffic": False,
                    "overlayFallbackOption": "3",
                    "lanDscp": "trust-lan",
                    "wanDscp": "be",
                    "internetPolicy": {
                    "policyList": [
                    "backhaul_via_overlay"
                    ],
                    "localBreakout": {
                    "primary": [],
                    "backup": []
                    },
                    "pathLoad": 1,
                    "serviceLevelObjective": 1,
                    "brownoutLossThreshold": 0,
                    "brownoutLatencyThreshold": 0,
                    "brownoutJitterThreshold": 0,
                    "bandwidthThreshold": 80,
                    "excludeBrownoutLinks": False
                    },
                    "zoneId": 0
                    }

                self.testA_bioID = postGmsRestSession(GmsRestURL.OVERLAYS_CONFIG, Overlay1)
                self.step.genInfo(" %s bioID = %s" % (self.overlayName,self.testA_bioID))

        ##############################################
        self.step.genStep("  ** Apply BIO to appliances **  ")
        aa = [{"nePk": self.nepks_selected[0], "overlayId": self.testA_bioID}, {"nePk": self.nepks_selected[1], "overlayId": self.testA_bioID}]

        postGmsRestSession(GmsRestURL.GMS_OVERLAYS_ASSOCIATION, aa)




    def Config_Overlay_with_OverlayACL_Not_Match(self,x):
        self.overlayName = "TestANotMatch"
        self.overlayName1 = "Overlay_TestANotMatch"
        self.step.genInfo("  == ** sp_names ** ==  ")
        self.step.genInfo(self.sp_names)
        self.step.genInfo("  == ** sp_names ** ==  ")

        self.step.genInfo("  == ** nepks_selected ** ==  ")
        self.step.genInfo(" nepks_selected = %s" % self.nepks_selected)
        self.step.genInfo("  == ** nepks_selected ** ==  ")

        self.step.genStep("Add acl on both appliances.")
        for spsession in self.spsessions:
            spsession.execute('no access-list %s 10' % self.acl_name)
            spsession.execute("access-list %s 10 permit matchstr any" % self.acl_name)

        self.step.genInfo("wan_labels = %s" % self.wan_labels)
        self.step.genStep(" Get MPLS1 Wan Interface Label ID")
        self.wan_label_ID = getGmsRestSession(GmsRestURL.GMS_INTERFACELABELS_WAN)
        self.step.genInfo(" wan_label_ID = %s" % self.wan_label_ID)
        for key,value in self.wan_label_ID.items():
            for k1,v1 in value.items():
                if k1 == "name":
                    if v1 == self.wan_labels[0]:
                        self.MPLS_id = key
                        self.step.genInfo(" MPLS1 id = %s" % self.MPLS_id)
                        break

        #############################################
        self.step.genStep(" DUT rtr, ip, nexthop ")
        rtra, ipa, nha = self.get_rtr_ip_nexthop(x)
        self.step.genInfo(" DUT rtra = %s, ipa = %s, nha = %s" % (rtra, ipa, nha))
        self.step.genStep(" Config DUT interface to have wan label to do overlay ")
        self.spsessions[0].execute("system router %s ip %s label %s" % (rtra,ipa,self.MPLS_id))
        time.sleep(5)
        #############################################
        self.step.genStep(" Config the other appliance MPLS1 on Wan Interface. ")
        self.spsessions[1].execute("system router %s ip %s label %s" % (self.appB_rtr,self.appB_ip,self.MPLS_id))
        #############################################

        self.testA_bioID = 0
        configedOverlay = getGmsRestSession(GmsRestURL.GMS_OVERLAYS_CONFIG)
        self.step.genInfo(" configedOverlay = %s" % configedOverlay)
        for a in configedOverlay:
            for key, value in a.items():
                if key == "name":
                    if value == self.overlayName:
                        for k1, v1 in a.items():
                            if k1 == "id":
                                self.testA_bioID = v1
                                break
        if self.testA_bioID != 0:
            self.step.genInfo(" %s exist id = %s" % (self.overlayName,self.testA_bioID))

        else:
            self.step.genInfo(" %s does NOT exist." % self.testA_bioID)
            self.step.genStep(" CREATE %s overlay " % self.overlayName)

            value_acl = """{\"data\":{\""""+self.overlayName1+"""\":{\"entry\":{\"1000\":{\"vlan\":\"4\",\"permit\":true,\"comment\":\"\"}}}},\"options\":{\"merge\":true,\"delDependent\":true}}"""
            Overlay1 = {
                "name": "%s" % self.overlayName,
                "topology": {
                "topologyType": 1,
                "hubs": [],
                "useRegions": False,
                "externalHubs": []
                },
                "match": {"overlayAcl":value_acl},
                "brownoutThresholds": {
                "loss": 0,
                "latency": 0,
                "jitter": 0
                },
                "wanPorts": {
                "primary": [
                "%s" % self.MPLS_id
                ],
                "secondary": [],
                "backup": [],
                "multiCrossConnect": {}
                },
                "bondingPolicy": 2,
                "useBackupOnBrownout": False,
                "pathLoading": 3,
                "minFecPercentage": 2,
                "maxFecPercentage": 20,
                "disqualifyBehavior": 1,
                "linkReorderFrequency": 2,
                "minPOCWait": 5,
                "maxPOCWait": 100,
                "fecWaitTime": 80,
                "useSecondaryOnBrownout": False,
                "wanLabelMap": {
                "1": {
                "priority": 0,
                "cost": 0,
                "boundaryBehavior": 1
                }
                },
                "trafficClass": "1",
                "tunnelUsagePolicy": {
                "1": {
                "condition": 1,
                "links": [
                "1-1"
                ]
                },
                "2": {
                "condition": 2,
                "links": [
                "1-1"
                ]
                }
                },
                "boostTraffic": False,
                "overlayFallbackOption": "1",
                "lanDscp": "trust-lan",
                "wanDscp": "be",
                "internetPolicy": {
                "policyList": [
                "backhaul_via_overlay"
                ],
                "localBreakout": {
                "primary": [],
                "backup": []
                },
                "pathLoad": 1,
                "serviceLevelObjective": 1,
                "brownoutLossThreshold": 0,
                "brownoutLatencyThreshold": 0,
                "brownoutJitterThreshold": 0,
                "bandwidthThreshold": 80,
                "excludeBrownoutLinks": False
                },
                "zoneId": 0
                }
            self.testA_bioID = postGmsRestSession(GmsRestURL.OVERLAYS_CONFIG, Overlay1)
            self.step.genInfo(" %s bioID = %s" % (self.overlayName,self.testA_bioID))


        ##############################################
        self.step.genStep("  ** Apply BIO to appliances **  ")
        aa = [{"nePk": self.nepks_selected[0], "overlayId": self.testA_bioID}, {"nePk": self.nepks_selected[1], "overlayId": self.testA_bioID}]

        postGmsRestSession(GmsRestURL.GMS_OVERLAYS_ASSOCIATION, aa)

    def Config_Overlay_Not_Match_Lan_Port(self,x):
        self.overlayName = "TestNotMatchLan"
        self.overlayName1 = "Overlay_TestNotMatchLan"
        self.step.genStep(" Get %s Interface Label ID" % self.A_interface_with_tg)
        self.lan_label_ID = getGmsRestSession(GmsRestURL.GMS_INTERFACELABELS_LAN)
        self.step.genInfo(" lan_label_ID = %s" % self.lan_label_ID)
        for key,value in self.lan_label_ID.items():
            for k1,v1 in value.items():
                if k1 == "name":
                    if v1 == "Data":
                        self.voice_id = key
                        self.step.genInfo(" VOICE id = %s" % self.voice_id)
                        break

        rtraLan, ipaLan, nhaLan = self.get_rtr_ip_nexthop(self.A_interface_with_tg)
        self.step.genStep(" Back to original %s rtr %s, ip %s, nha %s " % (x, rtra, ipa, nha))
        self.spsessions[0].execute("system router %s ip %s label %s" % (rtraLan,ipaLan,self.voice_id))
        time.sleep(5)

        self.step.genInfo("  == ** sp_names ** ==  ")
        self.step.genInfo(self.sp_names)
        self.step.genInfo("  == ** sp_names ** ==  ")

        self.step.genInfo("  == ** nepks_selected ** ==  ")
        self.step.genInfo(" nepks_selected = %s" % self.nepks_selected)
        self.step.genInfo("  == ** nepks_selected ** ==  ")

        self.step.genStep("Add acl on both appliances.")
        for spsession in self.spsessions:
            spsession.execute('no access-list %s 10' % self.acl_name)
            spsession.execute("access-list %s 10 permit matchstr any" % self.acl_name)

        self.step.genInfo("wan_labels = %s" % self.wan_labels)
        self.step.genStep(" Get MPLS1 Wan Interface Label ID")
        self.wan_label_ID = getGmsRestSession(GmsRestURL.GMS_INTERFACELABELS_WAN)
        self.step.genInfo(" wan_label_ID = %s" % self.wan_label_ID)
        for key,value in self.wan_label_ID.items():
            for k1,v1 in value.items():
                if k1 == "name":
                    if v1 == self.wan_labels[0]:
                        self.MPLS_id = key
                        self.step.genInfo(" MPLS1 id = %s" % self.MPLS_id)
                        break

        #############################################
        self.step.genStep(" DUT rtr, ip, nexthop ")
        rtra, ipa, nha = self.get_rtr_ip_nexthop(x)
        self.step.genInfo(" DUT rtra = %s, ipa = %s, nha = %s" % (rtra, ipa, nha))
        self.step.genStep(" Config DUT interface to have wan label to do overlay ")
        self.spsessions[0].execute("system router %s ip %s label %s" % (rtra,ipa,self.MPLS_id))
        time.sleep(5)
        #############################################
        self.step.genStep(" Config the other appliance MPLS1 on Wan Interface. ")
        self.spsessions[1].execute("system router %s ip %s label %s" % (self.appB_rtr,self.appB_ip,self.MPLS_id))
        #############################################
        self.testA_bioID = 0
        configedOverlay = getGmsRestSession(GmsRestURL.GMS_OVERLAYS_CONFIG)
        self.step.genInfo(" configedOverlay = %s" % configedOverlay)
        for a in configedOverlay:
            for key, value in a.items():
                if key == "name":
                    if value == self.overlayName:
                        for k1, v1 in a.items():
                            if k1 == "id":
                                self.testA_bioID = v1
                                break
        if self.testA_bioID != 0:
            self.step.genInfo(" %s exist id = %s" % (self.overlayName,self.testA_bioID))

        else:

            self.testA_bioID = 0
            configedOverlay = getGmsRestSession(GmsRestURL.GMS_OVERLAYS_CONFIG)
            self.step.genInfo(" configedOverlay = %s" % configedOverlay)
            for a in configedOverlay:
                for key, value in a.items():
                    if key == "name":
                        if value == self.overlayName:
                            for k1, v1 in a.items():
                                if k1 == "id":
                                    self.testA_bioID = v1
                                    break
            if self.testA_bioID != 0:
                self.step.genInfo(" %s exist id = %s" % (self.overlayName,self.testA_bioID))

            else:
                self.step.genInfo(" %s does NOT exist." % self.testA_bioID)
                self.step.genStep(" CREATE %s overlay " % self.overlayName)

                value_acl = """{\"data\":{\""""+self.overlayName1+"""\":{\"entry\":{\"1000\":{\"vlan\":\"4\",\"permit\":true,\"comment\":\"\"}}}},\"options\":{\"merge\":true,\"delDependent\":true}}"""

                Overlay1 = {
                    "name": "%s" % self.overlayName,
                    "topology": {
                    "topologyType": 1,
                    "hubs": [],
                    "useRegions": False,
                    "externalHubs": []
                    },
                    "match": {"interfaceLabel":"%s" % self.voice_id},
                    "brownoutThresholds": {
                    "loss": 0,
                    "latency": 0,
                    "jitter": 0
                    },
                    "wanPorts": {
                    "primary": [
                    "%s" % self.MPLS_id
                    ],
                    "secondary": [],
                    "backup": [],
                    "multiCrossConnect": {}
                    },
                    "bondingPolicy": 2,
                    "useBackupOnBrownout": False,
                    "pathLoading": 3,
                    "minFecPercentage": 2,
                    "maxFecPercentage": 20,
                    "disqualifyBehavior": 1,
                    "linkReorderFrequency": 2,
                    "minPOCWait": 5,
                    "maxPOCWait": 100,
                    "fecWaitTime": 80,
                    "useSecondaryOnBrownout": False,
                    "wanLabelMap": {
                    "1": {
                    "priority": 0,
                    "cost": 0,
                    "boundaryBehavior": 1
                    }
                    },
                    "trafficClass": "1",
                    "tunnelUsagePolicy": {
                    "1": {
                    "condition": 1,
                    "links": [
                    "1-1"
                    ]
                    },
                    "2": {
                    "condition": 2,
                    "links": [
                    "1-1"
                    ]
                    }
                    },
                    "boostTraffic": False,
                    "overlayFallbackOption": "1",
                    "lanDscp": "trust-lan",
                    "wanDscp": "be",
                    "internetPolicy": {
                    "policyList": [
                    "backhaul_via_overlay"
                    ],
                    "localBreakout": {
                    "primary": [],
                    "backup": []
                    },
                    "pathLoad": 1,
                    "serviceLevelObjective": 1,
                    "brownoutLossThreshold": 0,
                    "brownoutLatencyThreshold": 0,
                    "brownoutJitterThreshold": 0,
                    "bandwidthThreshold": 80,
                    "excludeBrownoutLinks": False
                    },
                    "zoneId": 0
                    }

                self.testA_bioID = postGmsRestSession(GmsRestURL.OVERLAYS_CONFIG, Overlay1)
                self.step.genInfo(" %s bioID = %s" % (self.overlayName,self.testA_bioID))

        ##############################################
        self.step.genStep("  ** Apply BIO to appliances **  ")
        aa = [{"nePk": self.nepks_selected[0], "overlayId": self.testA_bioID}, {"nePk": self.nepks_selected[1], "overlayId": self.testA_bioID}]

        postGmsRestSession(GmsRestURL.GMS_OVERLAYS_ASSOCIATION, aa)


    def Config_Overlay_With_OverlayACL_Drop(self,x):
        self.overlayName = "OlayACLDrop"
        self.overlayName1 = "Overlay_OlayACLDrop"

        self.step.genStep(" Get %s Interface Label ID" % self.A_interface_with_tg)
        self.lan_label_ID = getGmsRestSession(GmsRestURL.GMS_INTERFACELABELS_LAN)
        self.step.genInfo(" lan_label_ID = %s" % self.lan_label_ID)
        for key,value in self.lan_label_ID.items():
            for k1,v1 in value.items():
                if k1 == "name":
                    if v1 == "Voice":
                        self.voice_id = key
                        self.step.genInfo(" VOICE id = %s" % self.voice_id)
                        break

        self.step.genInfo("  == ** sp_names ** ==  ")
        self.step.genInfo(self.sp_names)
        self.step.genInfo("  == ** sp_names ** ==  ")

        self.step.genInfo("  == ** nepks_selected ** ==  ")
        self.step.genInfo(" nepks_selected = %s" % self.nepks_selected)
        self.step.genInfo("  == ** nepks_selected ** ==  ")
        self.step.genInfo("wan_labels = %s" % self.wan_labels)
        self.step.genStep(" Get MPLS1 Wan Interface Label ID")
        self.wan_label_ID = getGmsRestSession(GmsRestURL.GMS_INTERFACELABELS_WAN)
        self.step.genInfo(" wan_label_ID = %s" % self.wan_label_ID)
        for key,value in self.wan_label_ID.items():
            for k1,v1 in value.items():
                if k1 == "name":
                    if v1 == self.wan_labels[0]:
                        self.MPLS_id = key
                        self.step.genInfo(" MPLS1 id = %s" % self.MPLS_id)
                        break

        #############################################
        self.step.genStep(" DUT rtr, ip, nexthop ")
        rtra, ipa, nha = self.get_rtr_ip_nexthop(x)
        self.step.genInfo(" DUT rtra = %s, ipa = %s, nha = %s" % (rtra, ipa, nha))
        self.step.genStep(" Config DUT interface to have wan label to do overlay ")
        self.spsessions[0].execute("system router %s ip %s label %s" % (rtra,ipa,self.MPLS_id))
        time.sleep(5)
        #############################################
        self.step.genStep(" Config the other appliance MPLS1 on Wan Interface. ")
        self.spsessions[1].execute("system router %s ip %s label %s" % (self.appB_rtr,self.appB_ip,self.MPLS_id))
        #############################################
        self.testA_bioID = 0
        configedOverlay = getGmsRestSession(GmsRestURL.GMS_OVERLAYS_CONFIG)
        self.step.genInfo(" configedOverlay = %s" % configedOverlay)
        for a in configedOverlay:
            for key, value in a.items():
                if key == "name":
                    if value == self.overlayName:
                        for k1, v1 in a.items():
                            if k1 == "id":
                                self.testA_bioID = v1
                                break
        if self.testA_bioID != 0:
            self.step.genInfo(" %s exist id = %s" % (self.overlayName,self.testA_bioID))

        else:

            self.testA_bioID = 0
            configedOverlay = getGmsRestSession(GmsRestURL.GMS_OVERLAYS_CONFIG)
            self.step.genInfo(" configedOverlay = %s" % configedOverlay)
            for a in configedOverlay:
                for key, value in a.items():
                    if key == "name":
                        if value == self.overlayName:
                            for k1, v1 in a.items():
                                if k1 == "id":
                                    self.testA_bioID = v1
                                    break
            if self.testA_bioID != 0:
                self.step.genInfo(" %s exist id = %s" % (self.overlayName,self.testA_bioID))

            else:
                self.step.genInfo(" %s does NOT exist." % self.testA_bioID)
                self.step.genStep(" CREATE %s overlay " % self.overlayName)
                value_acl = """{\"data\":{\""""+self.overlayName1+"""\":{\"entry\":{\"1000\":{\"permit\":true,\"comment\":\"\"}}}},\"options\":{\"merge\":true,\"delDependent\":true}}"""

                Overlay1 = {
                    "name": "%s" % self.overlayName,
                    "topology": {
                    "topologyType": 1,
                    "hubs": [],
                    "useRegions": False,
                    "externalHubs": []
                    },
                    "match": {"overlayAcl":value_acl},
                    #"match": {"interfaceLabel":"%s" % self.voice_id},
                    #"match": {"acl": "anyacl"},
                    "brownoutThresholds": {
                    "loss": 0,
                    "latency": 0,
                    "jitter": 0
                    },
                    "wanPorts": {
                    "primary": [
                    "%s" % self.MPLS_id
                    ],
                    "secondary": [],
                    "backup": [],
                    "multiCrossConnect": {}
                    },
                    "bondingPolicy": 2,
                    "useBackupOnBrownout": False,
                    "pathLoading": 3,
                    "minFecPercentage": 2,
                    "maxFecPercentage": 20,
                    "disqualifyBehavior": 1,
                    "linkReorderFrequency": 2,
                    "minPOCWait": 5,
                    "maxPOCWait": 100,
                    "fecWaitTime": 80,
                    "useSecondaryOnBrownout": False,
                    "wanLabelMap": {
                    "1": {
                    "priority": 0,
                    "cost": 0,
                    "boundaryBehavior": 1
                    }
                    },
                    "trafficClass": "1",
                    "tunnelUsagePolicy": {
                    "1": {
                    "condition": 1,
                    "links": [
                    "1-1"
                    ]
                    },
                    "2": {
                    "condition": 2,
                    "links": [
                    "1-1"
                    ]
                    }
                    },
                    "boostTraffic": False,
                    "overlayFallbackOption": "3",
                    "lanDscp": "trust-lan",
                    "wanDscp": "be",
                    "internetPolicy": {
                    "policyList": [
                    "backhaul_via_overlay"
                    ],
                    "localBreakout": {
                    "primary": [],
                    "backup": []
                    },
                    "pathLoad": 1,
                    "serviceLevelObjective": 1,
                    "brownoutLossThreshold": 0,
                    "brownoutLatencyThreshold": 0,
                    "brownoutJitterThreshold": 0,
                    "bandwidthThreshold": 80,
                    "excludeBrownoutLinks": False
                    },
                    "zoneId": 0
                    }

                self.testA_bioID = postGmsRestSession(GmsRestURL.OVERLAYS_CONFIG, Overlay1)
                self.step.genInfo(" %s bioID = %s" % (self.overlayName,self.testA_bioID))

        ##############################################
        self.step.genStep("  ** Apply BIO to appliances **  ")
        aa = [{"nePk": self.nepks_selected[0], "overlayId": self.testA_bioID}, {"nePk": self.nepks_selected[1], "overlayId": self.testA_bioID}]

        postGmsRestSession(GmsRestURL.GMS_OVERLAYS_ASSOCIATION, aa)




    def Config_Overlay_Lan_Port_Only(self,x):
        self.overlayName = "TestLanPort"
        self.step.genStep(" Get %s Interface Label ID" % self.A_interface_with_tg)
        self.lan_label_ID = getGmsRestSession(GmsRestURL.GMS_INTERFACELABELS_LAN)
        self.step.genInfo(" lan_label_ID = %s" % self.lan_label_ID)
        for key,value in self.lan_label_ID.items():
            for k1,v1 in value.items():
                if k1 == "name":
                    if v1 == "Voice":
                        self.voice_id = key
                        self.step.genInfo(" VOICE id = %s" % self.voice_id)
                        break

        self.step.genInfo("wan_labels = %s" % self.wan_labels)
        self.step.genStep(" Get MPLS1 Wan Interface Label ID")
        self.wan_label_ID = getGmsRestSession(GmsRestURL.GMS_INTERFACELABELS_WAN)
        self.step.genInfo(" wan_label_ID = %s" % self.wan_label_ID)
        for key,value in self.wan_label_ID.items():
            for k1,v1 in value.items():
                if k1 == "name":
                    if v1 == self.wan_labels[0]:
                        self.MPLS_id = key
                        self.step.genInfo(" MPLS1 id = %s" % self.MPLS_id)
                        break

        #############################################
        self.step.genStep(" DUT rtr, ip, nexthop ")
        rtra, ipa, nha = self.get_rtr_ip_nexthop(x)
        self.step.genInfo(" DUT rtra = %s, ipa = %s, nha = %s" % (rtra, ipa, nha))
        self.step.genStep(" Config DUT interface to have wan label to do overlay ")
        self.spsessions[0].execute("system router %s ip %s label %s" % (rtra,ipa,self.MPLS_id))
        time.sleep(5)
        #############################################
        self.step.genStep(" Config the other appliance MPLS1 on Wan Interface. ")
        self.spsessions[1].execute("system router %s ip %s label %s" % (self.appB_rtr,self.appB_ip,self.MPLS_id))

        #############################################
        self.testA_bioID = 0
        configedOverlay = getGmsRestSession(GmsRestURL.GMS_OVERLAYS_CONFIG)
        self.step.genInfo(" configedOverlay = %s" % configedOverlay)
        for a in configedOverlay:
            for key, value in a.items():
                if key == "name":
                    if value == self.overlayName:
                        for k1, v1 in a.items():
                            if k1 == "id":
                                self.testA_bioID = v1
                                break
        if self.testA_bioID != 0:
            self.step.genInfo(" %s exist id = %s" % (self.overlayName,self.testA_bioID))

        else:

            self.testA_bioID = 0
            configedOverlay = getGmsRestSession(GmsRestURL.GMS_OVERLAYS_CONFIG)
            self.step.genInfo(" configedOverlay = %s" % configedOverlay)
            for a in configedOverlay:
                for key, value in a.items():
                    if key == "name":
                        if value == self.overlayName:
                            for k1, v1 in a.items():
                                if k1 == "id":
                                    self.testA_bioID = v1
                                    break
            if self.testA_bioID != 0:
                self.step.genInfo(" %s exist id = %s" % (self.overlayName,self.testA_bioID))

            else:
                self.step.genInfo(" %s does NOT exist." % self.testA_bioID)
                self.step.genStep(" CREATE %s overlay " % self.overlayName)

                Overlay1 = {
                    "name": "%s" % self.overlayName,
                    "topology": {
                    "topologyType": 1,
                    "hubs": [],
                    "useRegions": False,
                    "externalHubs": []
                    },
                    "match": {"interfaceLabel":"%s" % self.voice_id},
                    "brownoutThresholds": {
                    "loss": 0,
                    "latency": 0,
                    "jitter": 0
                    },
                    "wanPorts": {
                    "primary": [
                    "%s" % self.MPLS_id
                    ],
                    "secondary": [],
                    "backup": [],
                    "multiCrossConnect": {}
                    },
                    "bondingPolicy": 2,
                    "useBackupOnBrownout": False,
                    "pathLoading": 3,
                    "minFecPercentage": 2,
                    "maxFecPercentage": 20,
                    "disqualifyBehavior": 1,
                    "linkReorderFrequency": 2,
                    "minPOCWait": 5,
                    "maxPOCWait": 100,
                    "fecWaitTime": 80,
                    "useSecondaryOnBrownout": False,
                    "wanLabelMap": {
                    "1": {
                    "priority": 0,
                    "cost": 0,
                    "boundaryBehavior": 1
                    }
                    },
                    "trafficClass": "1",
                    "tunnelUsagePolicy": {
                    "1": {
                    "condition": 1,
                    "links": [
                    "1-1"
                    ]
                    },
                    "2": {
                    "condition": 2,
                    "links": [
                    "1-1"
                    ]
                    }
                    },
                    "boostTraffic": False,
                    "overlayFallbackOption": "1",
                    "lanDscp": "trust-lan",
                    "wanDscp": "be",
                    "internetPolicy": {
                    "policyList": [
                    "backhaul_via_overlay"
                    ],
                    "localBreakout": {
                    "primary": [],
                    "backup": []
                    },
                    "pathLoad": 1,
                    "serviceLevelObjective": 1,
                    "brownoutLossThreshold": 0,
                    "brownoutLatencyThreshold": 0,
                    "brownoutJitterThreshold": 0,
                    "bandwidthThreshold": 80,
                    "excludeBrownoutLinks": False
                    },
                    "zoneId": 0
                    }

                self.testA_bioID = postGmsRestSession(GmsRestURL.OVERLAYS_CONFIG, Overlay1)
                self.step.genInfo(" %s bioID = %s" % (self.overlayName,self.testA_bioID))


        ##############################################
        self.step.genStep("  ** Apply BIO to appliances **  ")
        aa = [{"nePk": self.nepks_selected[0], "overlayId": self.testA_bioID}, {"nePk": self.nepks_selected[1], "overlayId": self.testA_bioID}]

        postGmsRestSession(GmsRestURL.GMS_OVERLAYS_ASSOCIATION, aa)



    def Config_Overlay_Match_Lan_Port(self,x):
        self.overlayName = "TestMatchLan"
        self.overlayName1 = "Overlay_TestMatchLan"

        self.step.genStep(" Get %s Interface Label ID" % self.A_interface_with_tg)
        self.lan_label_ID = getGmsRestSession(GmsRestURL.GMS_INTERFACELABELS_LAN)
        self.step.genInfo(" lan_label_ID = %s" % self.lan_label_ID)
        for key,value in self.lan_label_ID.items():
            for k1,v1 in value.items():
                if k1 == "name":
                    if v1 == "Voice":
                        self.voice_id = key
                        self.step.genInfo(" VOICE id = %s" % self.voice_id)
                        break

        rtraLan, ipaLan, nhaLan = self.get_rtr_ip_nexthop(self.A_interface_with_tg)
        #self.step.genStep(" Back to original %s rtr %s, ip %s, nha %s " % (x, rtra, ipa, nha))
        self.spsessions[0].execute("system router %s ip %s label %s" % (rtraLan,ipaLan,self.voice_id))
        time.sleep(5)

        self.step.genInfo("  == ** sp_names ** ==  ")
        self.step.genInfo(self.sp_names)
        self.step.genInfo("  == ** sp_names ** ==  ")

        self.step.genInfo("  == ** nepks_selected ** ==  ")
        self.step.genInfo(" nepks_selected = %s" % self.nepks_selected)
        self.step.genInfo("  == ** nepks_selected ** ==  ")

        self.step.genStep("Add acl on both appliances.")
        for spsession in self.spsessions:
            spsession.execute('no access-list %s 10' % self.acl_name)
            spsession.execute("access-list %s 10 permit matchstr any" % self.acl_name)

        self.step.genInfo("wan_labels = %s" % self.wan_labels)
        self.step.genStep(" Get MPLS1 Wan Interface Label ID")
        self.wan_label_ID = getGmsRestSession(GmsRestURL.GMS_INTERFACELABELS_WAN)
        self.step.genInfo(" wan_label_ID = %s" % self.wan_label_ID)
        for key,value in self.wan_label_ID.items():
            for k1,v1 in value.items():
                if k1 == "name":
                    if v1 == self.wan_labels[0]:
                        self.MPLS_id = key
                        self.step.genInfo(" MPLS1 id = %s" % self.MPLS_id)
                        break

        #############################################
        self.step.genStep(" DUT rtr, ip, nexthop ")
        rtra, ipa, nha = self.get_rtr_ip_nexthop(x)
        self.step.genInfo(" DUT rtra = %s, ipa = %s, nha = %s" % (rtra, ipa, nha))
        self.step.genStep(" Config DUT interface to have wan label to do overlay ")
        self.spsessions[0].execute("system router %s ip %s label %s" % (rtra,ipa,self.MPLS_id))
        time.sleep(5)
        #############################################
        self.step.genStep(" Config the other appliance MPLS1 on Wan Interface. ")
        self.spsessions[1].execute("system router %s ip %s label %s" % (self.appB_rtr,self.appB_ip,self.MPLS_id))
        #############################################
        self.testA_bioID = 0
        configedOverlay = getGmsRestSession(GmsRestURL.GMS_OVERLAYS_CONFIG)
        self.step.genInfo(" configedOverlay = %s" % configedOverlay)
        for a in configedOverlay:
            for key, value in a.items():
                if key == "name":
                    if value == self.overlayName:
                        for k1, v1 in a.items():
                            if k1 == "id":
                                self.testA_bioID = v1
                                break
        if self.testA_bioID != 0:
            self.step.genInfo(" %s exist id = %s" % (self.overlayName,self.testA_bioID))

        else:

            self.testA_bioID = 0
            configedOverlay = getGmsRestSession(GmsRestURL.GMS_OVERLAYS_CONFIG)
            self.step.genInfo(" configedOverlay = %s" % configedOverlay)
            for a in configedOverlay:
                for key, value in a.items():
                    if key == "name":
                        if value == self.overlayName:
                            for k1, v1 in a.items():
                                if k1 == "id":
                                    self.testA_bioID = v1
                                    break
            if self.testA_bioID != 0:
                self.step.genInfo(" %s exist id = %s" % (self.overlayName,self.testA_bioID))

            else:
                self.step.genInfo(" %s does NOT exist." % self.testA_bioID)
                self.step.genStep(" CREATE %s overlay " % self.overlayName)

                #value_acl = """{\"data\":{\""""+self.overlayName1+"""\":{\"entry\":{\"1000\":{\"vlan\":\"4\",\"permit\":true,\"comment\":\"\"}}}},\"options\":{\"merge\":true,\"delDependent\":true}}"""

                Overlay1 = {
                    "name": "%s" % self.overlayName,
                    "topology": {
                    "topologyType": 1,
                    "hubs": [],
                    "useRegions": False,
                    "externalHubs": []
                    },
                    "match": {"interfaceLabel":"%s" % self.voice_id},
                    "brownoutThresholds": {
                    "loss": 0,
                    "latency": 0,
                    "jitter": 0
                    },
                    "wanPorts": {
                    "primary": [
                    "%s" % self.MPLS_id
                    ],
                    "secondary": [],
                    "backup": [],
                    "multiCrossConnect": {}
                    },
                    "bondingPolicy": 2,
                    "useBackupOnBrownout": False,
                    "pathLoading": 3,
                    "minFecPercentage": 2,
                    "maxFecPercentage": 20,
                    "disqualifyBehavior": 1,
                    "linkReorderFrequency": 2,
                    "minPOCWait": 5,
                    "maxPOCWait": 100,
                    "fecWaitTime": 80,
                    "useSecondaryOnBrownout": False,
                    "wanLabelMap": {
                    "1": {
                    "priority": 0,
                    "cost": 0,
                    "boundaryBehavior": 1
                    }
                    },
                    "trafficClass": "1",
                    "tunnelUsagePolicy": {
                    "1": {
                    "condition": 1,
                    "links": [
                    "1-1"
                    ]
                    },
                    "2": {
                    "condition": 2,
                    "links": [
                    "1-1"
                    ]
                    }
                    },
                    "boostTraffic": False,
                    "overlayFallbackOption": "1",
                    "lanDscp": "trust-lan",
                    "wanDscp": "be",
                    "internetPolicy": {
                    "policyList": [
                    "backhaul_via_overlay"
                    ],
                    "localBreakout": {
                    "primary": [],
                    "backup": []
                    },
                    "pathLoad": 1,
                    "serviceLevelObjective": 1,
                    "brownoutLossThreshold": 0,
                    "brownoutLatencyThreshold": 0,
                    "brownoutJitterThreshold": 0,
                    "bandwidthThreshold": 80,
                    "excludeBrownoutLinks": False
                    },
                    "zoneId": 0
                    }

                self.testA_bioID = postGmsRestSession(GmsRestURL.OVERLAYS_CONFIG, Overlay1)
                self.step.genInfo(" %s bioID = %s" % (self.overlayName,self.testA_bioID))


        ##############################################
        self.step.genStep("  ** Apply BIO to appliances **  ")
        aa = [{"nePk": self.nepks_selected[0], "overlayId": self.testA_bioID}, {"nePk": self.nepks_selected[1], "overlayId": self.testA_bioID}]

        postGmsRestSession(GmsRestURL.GMS_OVERLAYS_ASSOCIATION, aa)


    def Config_Overlay_with_OverlayACL(self,x):
        self.overlayName = "TestA3"
        self.overlayName1 = "Overlay_TestA3"
        self.step.genInfo("  == ** sp_names ** ==  ")
        self.step.genInfo(self.sp_names)
        self.step.genInfo("  == ** sp_names ** ==  ")

        self.step.genInfo("  == ** nepks_selected ** ==  ")
        self.step.genInfo(" nepks_selected = %s" % self.nepks_selected)
        self.step.genInfo("  == ** nepks_selected ** ==  ")

        self.step.genStep("Add acl on both appliances.")
        for spsession in self.spsessions:
            spsession.execute('no access-list %s 10' % self.acl_name)
            spsession.execute("access-list %s 10 permit matchstr any" % self.acl_name)

        self.step.genInfo("wan_labels = %s" % self.wan_labels)
        self.step.genStep(" Get MPLS1 Wan Interface Label ID")
        self.wan_label_ID = getGmsRestSession(GmsRestURL.GMS_INTERFACELABELS_WAN)
        self.step.genInfo(" wan_label_ID = %s" % self.wan_label_ID)
        for key,value in self.wan_label_ID.items():
            for k1,v1 in value.items():
                if k1 == "name":
                    if v1 == self.wan_labels[0]:
                        self.MPLS_id = key
                        self.step.genInfo(" MPLS1 id = %s" % self.MPLS_id)
                        break

        #############################################
        self.step.genStep(" DUT rtr, ip, nexthop ")
        rtra, ipa, nha = self.get_rtr_ip_nexthop(x)
        self.step.genInfo(" DUT rtra = %s, ipa = %s, nha = %s" % (rtra, ipa, nha))
        self.step.genStep(" Config DUT interface to have wan label to do overlay ")
        self.spsessions[0].execute("system router %s ip %s label %s" % (rtra,ipa,self.MPLS_id))
        time.sleep(5)
        #############################################
        self.step.genStep(" Config the other appliance MPLS1 on Wan Interface. ")
        self.spsessions[1].execute("system router %s ip %s label %s" % (self.appB_rtr,self.appB_ip,self.MPLS_id))
        #############################################

        self.testA_bioID = 0
        configedOverlay = getGmsRestSession(GmsRestURL.GMS_OVERLAYS_CONFIG)
        self.step.genInfo(" configedOverlay = %s" % configedOverlay)
        for a in configedOverlay:
            for key, value in a.items():
                if key == "name":
                    if value == self.overlayName:
                        for k1, v1 in a.items():
                            if k1 == "id":
                                self.testA_bioID = v1
                                break
        if self.testA_bioID != 0:
            self.step.genInfo(" %s exist id = %s" % (self.overlayName,self.testA_bioID))

        else:
            self.step.genInfo(" %s does NOT exist." % self.testA_bioID)
            self.step.genStep(" CREATE %s overlay " % self.overlayName)

            value_acl = """{\"data\":{\""""+self.overlayName1+"""\":{\"entry\":{\"1000\":{\"permit\":true,\"comment\":\"\"}}}},\"options\":{\"merge\":true,\"delDependent\":true}}"""

            Overlay1 = {
                "name": "%s" % self.overlayName,
                "topology": {
                "topologyType": 1,
                "hubs": [],
                "useRegions": False,
                "externalHubs": []
                },
                "match": {"overlayAcl":value_acl},
                "brownoutThresholds": {
                "loss": 0,
                "latency": 0,
                "jitter": 0
                },
                "wanPorts": {
                "primary": [
                "%s" % self.MPLS_id
                ],
                "secondary": [],
                "backup": [],
                "multiCrossConnect": {}
                },
                "bondingPolicy": 2,
                "useBackupOnBrownout": False,
                "pathLoading": 3,
                "minFecPercentage": 2,
                "maxFecPercentage": 20,
                "disqualifyBehavior": 1,
                "linkReorderFrequency": 2,
                "minPOCWait": 5,
                "maxPOCWait": 100,
                "fecWaitTime": 80,
                "useSecondaryOnBrownout": False,
                "wanLabelMap": {
                "1": {
                "priority": 0,
                "cost": 0,
                "boundaryBehavior": 1
                }
                },
                "trafficClass": "1",
                "tunnelUsagePolicy": {
                "1": {
                "condition": 1,
                "links": [
                "1-1"
                ]
                },
                "2": {
                "condition": 2,
                "links": [
                "1-1"
                ]
                }
                },
                "boostTraffic": False,
                "overlayFallbackOption": "1",
                "lanDscp": "trust-lan",
                "wanDscp": "be",
                "internetPolicy": {
                "policyList": [
                "backhaul_via_overlay"
                ],
                "localBreakout": {
                "primary": [],
                "backup": []
                },
                "pathLoad": 1,
                "serviceLevelObjective": 1,
                "brownoutLossThreshold": 0,
                "brownoutLatencyThreshold": 0,
                "brownoutJitterThreshold": 0,
                "bandwidthThreshold": 80,
                "excludeBrownoutLinks": False
                },
                "zoneId": 0
                }

            self.testA_bioID = postGmsRestSession(GmsRestURL.OVERLAYS_CONFIG, Overlay1)
            self.step.genInfo(" %s bioID = %s" % (self.overlayName,self.testA_bioID))

        ##############################################
        self.step.genStep("  ** Apply BIO to appliances **  ")
        aa = [{"nePk": self.nepks_selected[0], "overlayId": self.testA_bioID}, {"nePk": self.nepks_selected[1], "overlayId": self.testA_bioID}]

        postGmsRestSession(GmsRestURL.GMS_OVERLAYS_ASSOCIATION, aa)



    def Config_Not_Match_Appliance_ACL_Overlay(self,x):
        self.acl_name = "onlyONErule"
        self.ol_name = "test_ol_1"
        #####################################
        # remove applied overlay
        #self.deleteAssociateDUT()
        #####################################
        self.step.genInfo("  == ** sp_names ** ==  ")
        self.step.genInfo(self.sp_names)
        self.step.genInfo("  == ** sp_names ** ==  ")

        self.step.genInfo("  == ** nepks_selected ** ==  ")
        self.step.genInfo(" nepks_selected = %s" % self.nepks_selected)
        self.step.genInfo("  == ** nepks_selected ** ==  ")

        self.step.genStep("Add acl on both appliances.")
        for spsession in self.spsessions:
            spsession.execute('no access-list %s 10' % self.acl_name)
            spsession.execute(("access-list %s 10 permit matchstr either_ip:" + lab_credentials.get('ip_1095') + "/32") % self.acl_name)

        self.step.genInfo("wan_labels = %s" % self.wan_labels)
        self.step.genStep(" Get MPLS1 Wan Interface Label ID")
        self.wan_label_ID = getGmsRestSession(GmsRestURL.GMS_INTERFACELABELS_WAN)
        self.step.genInfo(" wan_label_ID = %s" % self.wan_label_ID)
        for key,value in self.wan_label_ID.items():
            for k1,v1 in value.items():
                if k1 == "name":
                    if v1 == self.wan_labels[0]:
                        self.MPLS_id = key
                        self.step.genInfo(" MPLS1 id = %s" % self.MPLS_id)
                        break

        #############################################
        self.step.genStep(" DUT rtr, ip, nexthop ")
        rtra, ipa, nha = self.get_rtr_ip_nexthop(x)
        self.step.genInfo(" DUT rtra = %s, ipa = %s, nha = %s" % (rtra, ipa, nha))
        self.step.genStep(" Config DUT interface to have wan label to do overlay ")
        self.spsessions[0].execute("system router %s ip %s label %s" % (rtra,ipa,self.MPLS_id))
        time.sleep(5)
        #############################################
        self.step.genStep(" Config the other appliance MPLS1 on Wan Interface. ")
        self.spsessions[1].execute("system router %s ip %s label %s" % (self.appB_rtr,self.appB_ip,self.MPLS_id))
        #############################################

        self.ol_id = 0
        configedOverlay = getGmsRestSession(GmsRestURL.GMS_OVERLAYS_CONFIG)
        self.step.genInfo(" configedOverlay = %s" % configedOverlay)
        for a in configedOverlay:
            for key, value in a.items():
                if key == "name":
                    if value == self.ol_name:
                        for k1, v1 in a.items():
                            if k1 == "id":
                                self.ol_id = v1
                                break
        if self.ol_id != 0:
            self.step.genInfo(" %s exist id = %s" % (self.ol_name,self.ol_id))

        else:
            self.step.genInfo(" %s does NOT exist." % self.ol_name)
            self.step.genStep(" CREATE %s overlay " % self.ol_name)
            ##############################################
            overlay_data = {"name": self.ol_name,
                        #"topology": {"topologyType": 2, "hubs": [self.sp_id], "useRegions": False},
                        "topology": {"topologyType": 1, "hubs": [], "useRegions": False},
                        "match": {"acl": self.acl_name},
                        "useBackupOnBrownout": False,  # Blackout:False ; Brownout:True
                        "bondingPolicy": 1,
                        "boostTraffic": False,
                        "overlayFallbackOption": "1",  # 1:Passthrough 3:Drop
                        "wanPorts": {"primary": [self.MPLS_id],
                                     "backup": []},
                        "trafficClass": "1", "lanDscp": "trust-lan", "wanDscp": "trust-lan",
                        "internetPolicy": {"policyList": ["backhaul_via_overlay", "local_breakout"],
                                           "localBreakout": {
                                               "primary": [self.MPLS_id],
                                               "backup": []}}
                        }



            self.ol_id = self.gmsrest.addOverlay(overlay_data)
            self.step.genInfo("  BIO ID = %s" % self.ol_id)


        ##############################################
        self.step.genStep("  ** Apply BIO to appliances **  ")
        aa = [{"nePk": self.nepks_selected[0], "overlayId": self.ol_id}, {"nePk": self.nepks_selected[1], "overlayId": self.ol_id}]

        postGmsRestSession(GmsRestURL.GMS_OVERLAYS_ASSOCIATION, aa)


    def Config_Overlay_Appliance_ACL_Drop(self,x):
        self.overlayName = "AppACLDrop"
        self.overlayName1 = "Overlay_AppACLDrop"

        self.step.genStep(" Get %s Interface Label ID" % self.A_interface_with_tg)
        self.lan_label_ID = getGmsRestSession(GmsRestURL.GMS_INTERFACELABELS_LAN)
        self.step.genInfo(" lan_label_ID = %s" % self.lan_label_ID)
        for key,value in self.lan_label_ID.items():
            for k1,v1 in value.items():
                if k1 == "name":
                    if v1 == "Voice":
                        self.voice_id = key
                        self.step.genInfo(" VOICE id = %s" % self.voice_id)
                        break

        self.step.genInfo("  == ** sp_names ** ==  ")
        self.step.genInfo(self.sp_names)
        self.step.genInfo("  == ** sp_names ** ==  ")

        self.step.genInfo("  == ** nepks_selected ** ==  ")
        self.step.genInfo(" nepks_selected = %s" % self.nepks_selected)
        self.step.genInfo("  == ** nepks_selected ** ==  ")

        self.step.genInfo("wan_labels = %s" % self.wan_labels)
        self.step.genStep(" Get MPLS1 Wan Interface Label ID")
        self.wan_label_ID = getGmsRestSession(GmsRestURL.GMS_INTERFACELABELS_WAN)
        self.step.genInfo(" wan_label_ID = %s" % self.wan_label_ID)
        for key,value in self.wan_label_ID.items():
            for k1,v1 in value.items():
                if k1 == "name":
                    if v1 == self.wan_labels[0]:
                        self.MPLS_id = key
                        self.step.genInfo(" MPLS1 id = %s" % self.MPLS_id)
                        break

        #############################################
        self.step.genStep(" DUT rtr, ip, nexthop ")
        rtra, ipa, nha = self.get_rtr_ip_nexthop(x)
        self.step.genInfo(" DUT rtra = %s, ipa = %s, nha = %s" % (rtra, ipa, nha))
        self.step.genStep(" Config DUT interface to have wan label to do overlay ")
        self.spsessions[0].execute("system router %s ip %s label %s" % (rtra,ipa,self.MPLS_id))
        time.sleep(5)
        #############################################
        self.step.genStep(" Config the other appliance MPLS1 on Wan Interface. ")
        self.spsessions[1].execute("system router %s ip %s label %s" % (self.appB_rtr,self.appB_ip,self.MPLS_id))
        #############################################
        self.testA_bioID = 0
        configedOverlay = getGmsRestSession(GmsRestURL.GMS_OVERLAYS_CONFIG)
        self.step.genInfo(" configedOverlay = %s" % configedOverlay)
        for a in configedOverlay:
            for key, value in a.items():
                if key == "name":
                    if value == self.overlayName:
                        for k1, v1 in a.items():
                            if k1 == "id":
                                self.testA_bioID = v1
                                break
        if self.testA_bioID != 0:
            self.step.genInfo(" %s exist id = %s" % (self.overlayName,self.testA_bioID))

        else:

            self.testA_bioID = 0
            configedOverlay = getGmsRestSession(GmsRestURL.GMS_OVERLAYS_CONFIG)
            self.step.genInfo(" configedOverlay = %s" % configedOverlay)
            for a in configedOverlay:
                for key, value in a.items():
                    if key == "name":
                        if value == self.overlayName:
                            for k1, v1 in a.items():
                                if k1 == "id":
                                    self.testA_bioID = v1
                                    break
            if self.testA_bioID != 0:
                self.step.genInfo(" %s exist id = %s" % (self.overlayName,self.testA_bioID))

            else:
                self.step.genInfo(" %s does NOT exist." % self.testA_bioID)
                self.step.genStep(" CREATE %s overlay " % self.overlayName)
                #value_acl = """{\"data\":{\""""+self.overlayName1+"""\":{\"entry\":{\"1000\":{\"permit\":true,\"comment\":\"\"}}}},\"options\":{\"merge\":true,\"delDependent\":true}}"""
                #value_acl = """{\"data\":{\""""+self.overlayName1+"""\":{\"entry\":{\"1000\":{\"vlan\":\"4\",\"permit\":true,\"comment\":\"\"}}}},\"options\":{\"merge\":true,\"delDependent\":true}}"""

                Overlay1 = {
                    "name": "%s" % self.overlayName,
                    "topology": {
                    "topologyType": 1,
                    "hubs": [],
                    "useRegions": False,
                    "externalHubs": []
                    },
                    #"match": {"overlayAcl":value_acl},
                    #"match": {"interfaceLabel":"%s" % self.voice_id},
                    "match": {"acl": "anyacl"},
                    "brownoutThresholds": {
                    "loss": 0,
                    "latency": 0,
                    "jitter": 0
                    },
                    "wanPorts": {
                    "primary": [
                    "%s" % self.MPLS_id
                    ],
                    "secondary": [],
                    "backup": [],
                    "multiCrossConnect": {}
                    },
                    "bondingPolicy": 2,
                    "useBackupOnBrownout": False,
                    "pathLoading": 3,
                    "minFecPercentage": 2,
                    "maxFecPercentage": 20,
                    "disqualifyBehavior": 1,
                    "linkReorderFrequency": 2,
                    "minPOCWait": 5,
                    "maxPOCWait": 100,
                    "fecWaitTime": 80,
                    "useSecondaryOnBrownout": False,
                    "wanLabelMap": {
                    "1": {
                    "priority": 0,
                    "cost": 0,
                    "boundaryBehavior": 1
                    }
                    },
                    "trafficClass": "1",
                    "tunnelUsagePolicy": {
                    "1": {
                    "condition": 1,
                    "links": [
                    "1-1"
                    ]
                    },
                    "2": {
                    "condition": 2,
                    "links": [
                    "1-1"
                    ]
                    }
                    },
                    "boostTraffic": False,
                    "overlayFallbackOption": "3",
                    "lanDscp": "trust-lan",
                    "wanDscp": "be",
                    "internetPolicy": {
                    "policyList": [
                    "backhaul_via_overlay"
                    ],
                    "localBreakout": {
                    "primary": [],
                    "backup": []
                    },
                    "pathLoad": 1,
                    "serviceLevelObjective": 1,
                    "brownoutLossThreshold": 0,
                    "brownoutLatencyThreshold": 0,
                    "brownoutJitterThreshold": 0,
                    "bandwidthThreshold": 80,
                    "excludeBrownoutLinks": False
                    },
                    "zoneId": 0
                    }

                self.testA_bioID = postGmsRestSession(GmsRestURL.OVERLAYS_CONFIG, Overlay1)
                self.step.genInfo(" %s bioID = %s" % (self.overlayName,self.testA_bioID))

        ##############################################
        self.step.genStep("  ** Apply BIO to appliances **  ")
        aa = [{"nePk": self.nepks_selected[0], "overlayId": self.testA_bioID}, {"nePk": self.nepks_selected[1], "overlayId": self.testA_bioID}]

        postGmsRestSession(GmsRestURL.GMS_OVERLAYS_ASSOCIATION, aa)




    def Config_Static_and_Overly_1(self,x):
        self.step.genInfo('MPLS_id = %s' % self.MPLS_id)
        #rtra, ipa, nha = self.get_rtr_ip_nexthop(x)
        #self.spsessions[0].execute("system router %s ip %s label %s" % (rtra, ipa, self.MPLS_id))
        rtraOther, ipaOther, nhaOther = self.get_rtr_ip_nexthop_theOther(self.appB_interf)
        self.spsessions[1].execute("system router %s ip %s label %s" % (self.appB_rtr, ipaOther, self.MPLS_id))
        time.sleep(5)
        self.acl_name = "anyacl"
        self.ol_name = "test_ol_1"
        #####################################
        # remove applied overlay
        #self.deleteAssociateDUT()
        #####################################
        self.step.genInfo("  == ** sp_names ** ==  ")
        self.step.genInfo(self.sp_names)
        self.step.genInfo("  == ** sp_names ** ==  ")
		
        self.step.genInfo("  == ** nepks_selected ** ==  ")
        self.step.genInfo(" nepks_selected = %s" % self.nepks_selected)
        self.step.genInfo("  == ** nepks_selected ** ==  ")
		
        self.step.genStep("Add acl on both appliances.")
        for spsession in self.spsessions:
            spsession.execute('no access-list %s 10' % self.acl_name)
            spsession.execute("access-list %s 10 permit matchstr any" % self.acl_name)
        
        self.step.genInfo("wan_labels = %s" % self.wan_labels)
        self.step.genStep(" Get MPLS1 Wan Interface Label ID")
        self.wan_label_ID = getGmsRestSession(GmsRestURL.GMS_INTERFACELABELS_WAN)
        self.step.genInfo(" wan_label_ID = %s" % self.wan_label_ID)
        for key,value in self.wan_label_ID.items():
            for k1,v1 in value.items():
                if k1 == "name":
                    if v1 == self.wan_labels[0]:
                        self.MPLS_id = key
                        self.step.genInfo(" MPLS1 id = %s" % self.MPLS_id)
                        break

        #############################################
        self.step.genStep(" DUT rtr, ip, nexthop ")
        rtra, ipa, nha = self.get_rtr_ip_nexthop(x)
        self.step.genInfo(" DUT rtra = %s, ipa = %s, nha = %s" % (rtra, ipa, nha))
        self.step.genStep(" Config DUT interface to have wan label to do overlay ")
        self.spsessions[0].execute("system router %s ip %s label %s" % (rtra,ipa,self.MPLS_id))
        time.sleep(5)
        #############################################
        self.step.genStep(" Config the other appliance MPLS1 on Wan Interface. ")
        self.spsessions[1].execute("system router %s ip %s label %s" % (self.appB_rtr,self.appB_ip,self.MPLS_id))
        #############################################

        self.ol_id = 0
        configedOverlay = getGmsRestSession(GmsRestURL.GMS_OVERLAYS_CONFIG)
        self.step.genInfo(" configedOverlay = %s" % configedOverlay)
        for a in configedOverlay:
            for key, value in a.items():
                if key == "name":
                    if value == self.ol_name:
                        for k1, v1 in a.items():
                            if k1 == "id":
                                self.ol_id = v1
                                break
        if self.ol_id != 0:
            self.step.genInfo(" %s exist id = %s" % (self.ol_name,self.ol_id))

        else:
            self.step.genInfo(" %s does NOT exist." % self.ol_name)
            self.step.genStep(" CREATE %s overlay " % self.ol_name)
            ##############################################
            overlay_data = {"name": self.ol_name,
                        #"topology": {"topologyType": 2, "hubs": [self.sp_id], "useRegions": False},
                        "topology": {"topologyType": 1, "hubs": [], "useRegions": False},
                        "match": {"acl": self.acl_name},
                        "useBackupOnBrownout": False,  # Blackout:False ; Brownout:True
                        "bondingPolicy": 1,
                        "boostTraffic": False,
                        "overlayFallbackOption": "1",  # 1:Passthrough 3:Drop
                        "wanPorts": {"primary": [self.MPLS_id],
                                     "backup": []},
                        "trafficClass": "1", "lanDscp": "trust-lan", "wanDscp": "trust-lan",
                        "internetPolicy": {"policyList": ["backhaul_via_overlay", "local_breakout"],
                                           "localBreakout": {
                                               "primary": [self.MPLS_id],
                                               "backup": []}}
                        }



            self.ol_id = self.gmsrest.addOverlay(overlay_data)
            self.step.genInfo("  BIO ID = %s" % self.ol_id)


        ##############################################
        self.step.genStep("  ** Apply BIO to appliances **  ")
        aa = [{"nePk": self.nepks_selected[0], "overlayId": self.ol_id}, {"nePk": self.nepks_selected[1], "overlayId": self.ol_id}]

        postGmsRestSession(GmsRestURL.GMS_OVERLAYS_ASSOCIATION, aa) 



    def Config_Static_and_Overly(self):
    
        self.acl_name = "anyacl"
        self.ol_name = "test_ol_1"
        #####################################
        # remove applied overlay
        #appliances = getGmsRestSession(GmsRestURL.APPLIANCE)
        #self.step.genInfo("THE LIST OF APPLIANCES: ")
        #self.step.genInfo(json.dumps(appliances, indent=3))
        #self.deleteAssociateDUT()
        #####################################
        self.step.genInfo("  == ** sp_names ** ==  ")
        self.step.genInfo(self.sp_names)
        self.step.genInfo("  == ** sp_names ** ==  ")
        self.step.genInfo("  == ** nepks_selected ** ==  ")
        #nepks_selected = [x['nePk'] for x in [x for x in appliances if x['hostName'] in self.sp_names]]
        self.step.genInfo(" nepks_selected = %s" % self.nepks_selected)
        self.step.genInfo("  == ** nepks_selected ** ==  ")
        
        #results = getGmsRestSession(GmsRestURL.GMS_OVERLAYS_ASSOCIATION)
        #self.step.genInfo( " **** GMS RESULT START **** ")
        #self.step.genInfo(results)
        #self.step.genInfo( " **** GMS RESULT END **** ")
        #for key, value in list(results.items()):
        #    if len(value) != 0:
        #        self.gmsrest.removeApplyOverlays_for_2_appliances_gms_93(nepks_selected, key)
        ######################################
        # delete BIO
        #bio_id = self.Find_BIO_ID(self.ol_name)
        #if bio_id != None:
        #    self.step.genInfo(" Got bio id, delete this BIO in next step.")
        #    deleteGmsRestSession(GmsRestURL.GMS_OVERLAYS_CONFIG_OVERLAY_ID % bio_id)
        #    #deleteGmsRestSession(GmsRestURL.GMS_OVERLAYS_CONFIG_OVERLAY_ID % self.ol_id)
        #else:
        #    self.step.genInfo(" NOT find bio id, move on to create a bio in next step.")

        #self.gmsrest.delOverlays()
           
        self.step.genStep("Add acl on both appliances.")
        for spsession in self.spsessions:
            spsession.execute('no access-list %s 10' % self.acl_name)
            spsession.execute("access-list %s 10 permit matchstr any" % self.acl_name)        
        
        #self.gms = getGmsRestSession(GmsRestURL.APPLIANCE)
        #self.step.genInfo(json.dumps(self.gms, indent=4))
        #self.sp_id = list(filter(lambda x: x['hostName'] == self.sps[0]['name'], getGmsRestSession(GmsRestURL.APPLIANCE)))[0]['id']    
        
        self.step.genInfo("wan_labels = %s" % self.wan_labels)
        self.step.genStep(" Get MPLS1 Wan Interface Label ID")

        self.ol_id = 0
        configedOverlay = getGmsRestSession(GmsRestURL.GMS_OVERLAYS_CONFIG)
        self.step.genInfo(" configedOverlay = %s" % configedOverlay)
        for a in configedOverlay:
            for key, value in a.items():
                if key == "name":
                    if value == self.ol_name:
                        for k1, v1 in a.items():
                            if k1 == "id":
                                self.ol_id = v1
                                break
        if self.ol_id != 0:
            self.step.genInfo(" %s exist id = %s" % (self.ol_name,self.ol_id))
        else:
            self.step.genInfo(" %s does NOT exist." % self.ol_name)
            self.step.genStep(" CREATE %s overlay " % self.ol_name)
            ##############################################
            overlay_data = {"name": self.ol_name,
                        #"topology": {"topologyType": 2, "hubs": [self.sp_id], "useRegions": False},
                        "topology": {"topologyType": 1, "hubs": [], "useRegions": False},
                        "match": {"acl": self.acl_name},
                        "useBackupOnBrownout": False,  # Blackout:False ; Brownout:True
                        "bondingPolicy": 1,
                        "boostTraffic": False,
                        "overlayFallbackOption": "1",  # 1:Passthrough 3:Drop
                        "wanPorts": {"primary": [self.MPLS_id],
                                     "backup": []},
                        "trafficClass": "1", "lanDscp": "trust-lan", "wanDscp": "trust-lan",
                        "internetPolicy": {"policyList": ["backhaul_via_overlay", "local_breakout"],
                                           "localBreakout": {
                                               "primary": [self.MPLS_id],
                                               "backup": []}}
                        }


 
            self.ol_id = self.gmsrest.addOverlay(overlay_data)
            self.step.genInfo("  BIO ID = %s" % self.ol_id)
        #############################################
        self.step.genStep(" DUT rtr, ip, nexthop ")
        rtra, ipa, nha = self.get_rtr_ip_nexthop(x)
        self.step.genInfo(" DUT rtra = %s, ipa = %s, nha = %s" % (rtra, ipa, nha))
        self.step.genStep(" Config DUT interface to have wan label to do overlay ")
        self.spsessions[0].execute("system router %s ip %s label %s" % (rtra,ipa,self.MPLS_id))
        time.sleep(5)
        #############################################
        self.step.genStep(" Config the other appliance MPLS1 on Wan Interface. ")
        self.spsessions[1].execute("system router %s ip %s label %s" % (self.appB_rtr,self.appB_ip,self.MPLS_id))
        ##############################################
        self.step.genStep("  ** Apply BIO to appliances **  ")
        aa = [{"nePk": self.nepks_selected[0], "overlayId": self.ol_id}, {"nePk": self.nepks_selected[1], "overlayId": self.ol_id}]

        postGmsRestSession(GmsRestURL.GMS_OVERLAYS_ASSOCIATION, aa)


        '''
        ##########################################################################
        #create static route
        x = "twan0"
        rtra, ipa, nha = self.get_rtr_ip_nexthop(x)
        
        data = { "prefix": {
                self.appB_wan_ip_24: {
                "nhop": {
                    nha: {
                    "interface": {
                    "default": {
                    "dir": "ANY",
                    "metric": 50,
                    "comment": "",
                    "zone_id": 65534
                    }
                    }
                    }
                }
            }}}
        
        
        
        ret = appliancePostBySp(RestURL.STATIC_ROUTE_VRF, data, self.sps[0]) 
        
        ####################################################################
        y = "wan0"
        rtra_theOther, ipa_theOther, nha_theOther = self.get_rtr_ip_nexthop_theOther(y)
        
        data1 = { "prefix": {
                self.appA_wan_ip_24: {
                "nhop": {
                    nha_theOther: {
                    "interface": {
                    "default": {
                    "dir": "ANY",
                    "metric": 50,
                    "comment": "",
                    "zone_id": 65534
                    }
                    }
                    }
                }
            }}}
        
        
        
        ret = appliancePostBySp(RestURL.STATIC_ROUTE_VRF, data1, self.sps[1])               
                
       
      
        ######################################################################
        bonding_policy_map = {"1": "High availability",
                              "2": "High quality",
                              "3": "High throughput",
                              "4": "High efficiency"}        
        
        
       
        
        overlay_data = {"name": self.ol_name,
                        #"topology": {"topologyType": 2, "hubs": [self.sp_id], "useRegions": False},
                        "topology": {"topologyType": 1, "hubs": [], "useRegions": False},
                        "match": {"acl": self.acl_name},
                        "useBackupOnBrownout": False,  # Blackout:False ; Brownout:True
                        "bondingPolicy": 1,
                        "boostTraffic": False,
                        "overlayFallbackOption": "1",  # 1:Passthrough 3:Drop
                        "wanPorts": {"primary": [self.MPLS_id],
                                     "backup": []},
                        "trafficClass": "1", "lanDscp": "trust-lan", "wanDscp": "trust-lan",
                        "internetPolicy": {"policyList": ["backhaul_via_overlay", "local_breakout"],
                                           "localBreakout": {
                                               "primary": [self.MPLS_id],
                                               "backup": []}}
                        }
        

        self.ol_id = self.gmsrest.addOverlay(overlay_data)
        self.step.genInfo("  BIO ID = %s" % self.ol_id)
        #appliances = getGmsRestSession(GmsRestURL.APPLIANCE)
        #self.step.genInfo("THE LIST OF APPLIANCES: ")
        #self.step.genInfo(json.dumps(appliances, indent=3))
        
        #nepks_selected = [x['nePk'] for x in [x for x in appliances if x['hostName'] in self.sp_names]]
        #self.step.genInfo(" nepks_selected = %s" % nepks_selected)
        self.step.genStep("  ** Apply BIO to appliances **  ")
        
        aa = [{"nePk": nepks_selected[0], "overlayId": "1"}, {"nePk": nepks_selected[1], "overlayId": "1"}]
        
        postGmsRestSession(GmsRestURL.GMS_OVERLAYS_ASSOCIATION, aa)
        #GMS_OVERLAYS_ASSOCIATION  GMS_OVERLAYS_REMOVE
        
        #self.gmsrest.addApplyOverlays(nepk=nepks_selected, overlayid=self.ol_id)                        
        
        
        self.step.genStep("Wait for 90 secs for tunnel to establish.")
        time.sleep(90)
        self.flag2 = 0
        for x in range(3):
            self.a1 = self.spsessions[0].execute("show tunnel summary")
            self.m1 = re.search(r'tunnel_\d+', self.a1)
            if self.m1 == None:
                self.gmsrest.addApplyOverlays(nepk=nepks_selected, overlayid=self.ol_id)
                #self.gmsrest.addApplyOverlays(nepk=nepks_selected, overlayid=self.ol_id1)
                self.step.genInfo(" Not found tunnel, apply again, wait another 90 minutes. ")
                time.sleep(90)
            else:
                self.flag2 = 1
                break        
        
        if self.flag2 != 1:
            raise AssertionError(" Can not find tunnels in appliance. ")
        '''
        ############################################################
        # Check tunnels   
        time.sleep(60)        
        self.a1 = self.spsessions[0].execute("show tunnel summary")
        #self.step.genInfo(json.dumps(self.a1, indent=4))
        y = 0
        self.flag=0
        for x in range(5):        
            self.a2 = re.findall(r'tunnel_\d+', self.a1)  
            self.n1 = re.search(r'Down', self.a2[0])
            #self.n2 = re.search(r'Down', self.a2[1])            
            if self.n1 == None:
                self.flag0 = 1
                break
            else:
                time.sleep(15)            
        if self.flag0 == 0:
            raise AssertionError("Tunnels are not up. ")   

        time.sleep(30)
        self.a1 = self.spsessions[1].execute("show tunnel summary")
        #self.step.genInfo(json.dumps(self.a1, indent=4))
        y = 0
        self.flag=0
        for x in range(5):        
            self.a2 = re.findall(r'tunnel_\d+', self.a1)  
            self.step.genInfo(' ==== Appliance 1 a2 starts ==== ')
            self.step.genInfo(self.a2)
            self.step.genInfo(' ==== a2 end ==== ')
            if len(self.a2) != 0:
                self.n1 = re.search(r'Down', self.a2[0])
                self.step.genInfo(" ===== Appliance 1 n1 starts ===== ")
                self.step.genInfo(self.n1)
                self.step.genInfo(" ===== n1 end ===== ")
                #self.n2 = re.search(r'Down', self.a2[1])            
                if self.n1 == None:
                    self.flag0 = 1
                    break
                else:
                    time.sleep(15)            
        if self.flag0 == 0:
            raise AssertionError("Tunnels are not up. ") 
        
        
        
        
        
        
        

    def disable_vrf(self):
        labels = getGmsRestSession(GmsRestURL.VRF_SEGMENTS)
        self.step.genInfo(json.dumps(labels,indent=4))
        labels2 = labels.pop("0")
        self.step.genInfo(json.dumps(labels2,indent=4))
        self.step.genInfo(" ========================== ")
        self.step.genInfo(json.dumps(labels,indent=4))
        self.lst1 = []
        for a1 in list(labels.keys()):
            self.step.genInfo(a1)
            for key in list(labels[a1].keys()):
                self.step.genInfo(key)
                if key == "id":
                    self.lst1.append(labels[a1][key])
        
        self.step.genInfo(self.lst1)
        for b1 in self.lst1:        
            deleteGmsRestSession(GmsRestURL.VRF_SEGMENTS_DELETE % b1)
        
        t1 = {
            "enable": False
            }        
        postGmsRestSession(GmsRestURL.VRF_ENABLE, t1)       



    def delete_appliance_from_overlay(self,test_ol_id):
        self.appliances = getGmsRestSession(GmsRestURL.APPLIANCE)
        #self.step.genInfo("THE LIST OF APPLIANCES: ")
        #self.step.genInfo(json.dumps(self.appliances, indent=3))    
        self.nepks_selected = [x['nePk'] for x in [x for x in self.appliances if x['hostName'] in self.sp_names]]                
        #self.step.genInfo(" ========== nepks_selected ========== ")
        #self.step.genInfo(self.nepks_selected)

        for b in self.nepks_selected:
            deleteGmsRestSession(GmsRestURL.GMS_OVERLAYS_ASSOCIATION_ID_NEPK % (self.test_ol_id,b)) 
       

    def get_test_ol_id(self):
        self.overlayID = getGmsRestSession(GmsRestURL.GMS_OVERLAYS_CONFIG)
        #self.step.genInfo(" ========= test_ol index ================ ")
        #self.step.genInfo(json.dumps(self.overlayID, indent=4))
 
        try:
            self.test_ol_overlay = list(filter(lambda x: x['name'] == 'test_ol', self.overlayID))[0] 
        except (IndexError):
            self.step.genInfo(" not find overlay test_ol")
            self.test_ol_overlay = {} 

        if len(self.test_ol_overlay) != 0:
            #self.step.genInfo(" =============== test_ol_overlay ================ ")
            #self.step.genInfo(json.dumps(self.test_ol_overlay, indent=4))        
            self.test_ol_id = self.test_ol_overlay["id"]   
            self.step.genInfo("test_ol id = %s" % self.test_ol_id)            
            return self.test_ol_id
        else:
            return False



    def show_interface_forSwitch_adminDown(self, spnum, intf):
        self.spsessions[0].flush()
        self.cliout = []
        time.sleep(10)
        self.a1 = self.spsessions[0].execute("show interface %s" % intf)  
        self.step.genInfo(self.a1) 
        self.step.genInfo(" ************************** " )        
        self.out7 = self.a1.split("\n")
        self.step.genInfo(self.out7) 
        for aa in self.out7:        
            self.m6 = re.search('Admin up:\s+(.*)', aa) 
            if self.m6 != None:
                s1 = self.m6.group()
                s2 = self.m6.group(1)
                s3 = s2.split("\r")
                self.step.genInfo(s3)
                s4 = s2.replace("\r","")
                self.step.genInfo(s4)
                self.cliout.append(s4)
        #if s4 == "yes":
        #    self.step.genInfo("answer is yes. This is s4")   
        #else:
        #    self.step.genInfo(" answer is not yes. This is s4")
        

        self.a2 = self.spsessions[0].execute("show interface %s" % intf)  
        self.step.genInfo(self.a2) 
        self.step.genInfo(" ************************** " )        
        self.out7 = self.a2.split("\n")
        self.step.genInfo(self.out7) 
        for aa in self.out7:        
            self.m6 = re.search('Link up:\s+(.*)', aa) 
            if self.m6 != None:
                s1 = self.m6.group()
                s2 = self.m6.group(1)
                s3 = s2.split("\r")
                self.step.genInfo(s3)
                s4 = s2.replace("\r","")
                self.step.genInfo(s4)
                self.cliout.append(s4)
        #if s4 == "yes":
        #    self.step.genInfo("answer is yes. This is s4")
        #    self.cliout.append(s4)
        #else:
        #    self.step.genInfo(" answer is not yes. This is s4")
        
        return self.cliout


    def delete_appliance_net_interface_configD(self,x,vlan_num):
        #for key in list(self.Aruba8325_Fiber_Wan_vlan_dic1.keys()):
        #    if key == x:
        #        self.switch1_interf = self.Aruba8325_Fiber_Wan_vlan_dic1[key][0]
        #        self.vlan_num = self.Aruba8325_Fiber_Wan_vlan_dic1[key][1]
        #        self.step.genInfo("The current interface = %s" % x)
        #        self.step.genInfo(" vlan number = %s" % self.vlan_num)
        self.applianceVlan = x+'.'+vlan_num
        self.spsessions[0].execute("internal set delete - /net/interface/config/%s " % self.applianceVlan)
                

    def delete_net_interface_config(self):
        for b in self.onlywan:
            self.spsessions[0].execute("internal set delete - /net/interface/config/%s.2200 " % b)
            
        for b1 in self.onlylan:    
            self.spsessions[0].execute("internal set delete - /net/interface/config/%s.2200 " % b1)
            
        for b in self.justwan:
            self.spsessions[0].execute("internal set delete - /net/interface/config/%s.2200 " % b)
            
        for b1 in self.justlan:    
            self.spsessions[0].execute("internal set delete - /net/interface/config/%s.2200 " % b1)            
            
            
    def check_interfaceUI_binding(self, allhere): 
        self.findall = allhere    
        self.flag10 = 0
        for a1 in self.findall:
            m10 = re.search('\.\d+', a1)
            if m10 != None:
                self.step.genInfo("\nFound interface has .2200")
                self.flag10 = 1
                raise AssertionError(" Found interface has .2200")
            else:
                self.step.genInfo("\n Not find interface has .2200")
    
    def check_interfaceUI_binding2(self):
        self.out1 = self.spsessions[0].execute("internal query iterate subtree /cn/tunneld/system/config/router")
        self.rtr1 = re.findall('rtr1', self.out1)
        if len(self.rtr1) == 4:
            self.step.genInfo(" %s rtr1 has problem, should be more than 3 lines. " % self.sp_names[0])
            raise AssertionError(" rtr1 has only 3 lines. ")
        else:
            self.step.genInfo(" rtr1 has many lines . ")
            
        self.rtr2 = re.findall('rtr2', self.out1)
        if len(self.rtr2) == 4:
            self.step.genInfo(" %s rtr2 has problem, should be more than 3 lines. " % self.sp_names[0])
            raise AssertionError(" rtr2 has only 3 lines. ")
        else:
            self.step.genInfo(" rtr2 has many lines . ")
        
        
    def check_internal_net_interface_config(self):
        self.out1 = self.spsessions[0].execute("internal q i - /net/interface/config") 
        if len(self.onlytlan) != 0:
            self.tlanInt = self.onlytlan[0]
            self.tlanVlan = self.tlanInt+"."+"2200"
            self.m1 = re.search(r'%s' % self.tlanVlan, self.out1)
            if self.m1 != None:
                self.step.genInfo(" tlan Vlan didn't delete .")
                raise AssertionError(" Vlan didn't delete. ")
            else:
                self.step.genInfo(" tlan Vlan not find in internal net interface config. ")
            
        if len(self.onlytwan) != 0:
            self.twanInt = self.onlytwan[0]
            self.twanVlan = self.twanInt+"."+"2200"
            self.m2 = re.search(r'%s' % self.twanVlan, self.out1)
            if self.m2 != None:
                self.step.genInfo(" twan Vlan didn't delete .")
                raise AssertionError(" Vlan didn't delete. ")
            else:
                self.step.genInfo(" twan Vlan not find in internal net interface config. ")
                       
        if len(self.justlan) != 0:
            self.lanInt = self.justlan[0]
            self.lanVlan = self.lanInt+"."+"2200"
            self.m3 = re.search(r'%s' % self.lanVlan, self.out1)
            if self.m3 != None:
                self.step.genInfo(" lan Vlan didn't delete .")
                raise AssertionError(" Vlan didn't delete. ")
            else:
                self.step.genInfo(" lan Vlan not find in internal net interface config. ")    
                
            
        if len(self.justwan) != 0:
            self.wanInt = self.justwan[0]
            self.wanVlan = self.wanInt+"."+"2200"
            self.m4 = re.search(r'%s' % self.wanVlan, self.out1)
            if self.m4 != None:
                self.step.genInfo(" wan Vlan didn't delete .")
                raise AssertionError(" Vlan didn't delete. ") 
            else:
                self.step.genInfo(" wan Vlan not find in internal net interface config. ")
                    




    def get_interfaceUI_binding(self):
        self.out1 = self.spsessions[0].execute("internal query iterate subtree /cn/tunneld/system/config/router")
        self.step.genInfo(self.out1)
        
        #self.f1.write(self.out1)
        
        self.findall = re.findall('ifname = (.*) \(', self.out1)
        self.step.genInfo('\n')
        self.step.genInfo(self.findall)
        return self.findall  

       
       
    def get_Nexus_L3Switch_port_mac(self, x):
        for x in self.onlytwan:
            if x == self.twan0[0]:
                self.nexus_port_1 = self.nexus_mac[0]
                self.nexus_port_mac_1 = self.nexus_mac[1]
                return self.nexus_port_1, self.nexus_port_mac_1
                
            elif x == self.twan1[0]:
                self.nexus_port_2 = self.nexus_mac[2]
                self.nexus_port_mac_2 = self.nexus_mac[3]
                return self.nexus_port_2, self.nexus_port_mac_2
                
            elif x == self.twan2[0]:
                self.nexus_port_3 = self.nexus_mac[4]
                self.nexus_port_mac_3 = self.nexus_mac[5]
                return self.nexus_port_3, self.nexus_port_mac_3
                
                
    def get_Arista_L3Switch_port_mac(self, x):
        for x in self.onlytlan:
            if x == self.tlan0[0]:
                self.arista_port_1 = self.arista_mac[0]
                self.arista_port_mac_1 = self.arista_mac[1]
                return self.arista_port_1, self.arista_port_mac_1
                
            elif x == self.tlan1[0]:
                self.arista_port_2 = self.arista_mac[2]
                self.arista_port_mac_2 = self.arista_mac[3]
                return self.arista_port_2, self.arista_port_mac_2
                
            elif x == self.tlan2[0]:
                self.arista_port_3 = self.arista_mac[4]
                self.arista_port_mac_3 = self.arista_mac[5]
                return self.arista_port_3, self.arista_port_mac_3            


    def admin_action_interfaces(self, interface, action):
        if action == 'up':
            self.spsessions[0].execute("no interface %s shut" % interface)
            time.sleep(30)
        else:
            self.spsessions[0].execute("interface %s shut" % interface)        
            #map(lambda y: self.spsessions[0].execute("no interface %s shut" % y), self.total_interface)
            time.sleep(30)

    def admin_down_interfaces(self):
        list(map(lambda y: self.spsessions[0].execute("interface %s shut" % y), self.total_interface))
        time.sleep(30)        


    def admin_up_interfaces(self):
        list(map(lambda y: self.spsessions[0].execute("no interface %s shut" % y), self.total_interface))
        time.sleep(30)        


    def which_transceiver(self, interface):
        self.step.genInfo(" pass in the interface = %s " % interface)
        if interface == self.twan0_transceiver[0]:
            return self.twan0_transceiver     
        elif interface == self.twan1_transceiver[0]:
            return self.twan1_transceiver
        elif interface == self.twan2_transceiver[0]:
            return self.twan2_transceiver

        elif interface == self.tlan0_transceiver[0]:
            return self.tlan0_transceiver     
        elif interface == self.tlan1_transceiver[0]:
            return self.tlan1_transceiver
        elif interface == self.tlan2_transceiver[0]:
            return self.tlan2_transceiver                

    def compare_twan_transceiver_with_master_info(self, x):
        for key in list(self.TWAN_transceiver_dic1.keys()):
            if key == x:
                self.transceiver = self.TWAN_transceiver_dic1[key]
        
        self.transceiver = self.transceiver.split(' ')
        self.step.genInfo(json.dumps(self.transceiver, indent=4))
        
        self.step.genInfo(" \n\n ************************************************** \n\n")
        
        self.cli = self.tranceiver_interface_detail(x)
        self.step.genInfo(json.dumps(self.cli,indent=4))
        
        self.flag1 = 0
        self.flag2 = 0
        self.flag3 = 0
        self.flag4 = 0
        self.flag5 = 0
        self.flag6 = 0
        for a in self.transceiver:
            if self.cli['Type'] == a:
                self.step.genInfo(" Type - cli match master.")
                self.flag1 = 1
                break
        for a in self.transceiver:
            if self.cli['Part Number'] == a:
                self.step.genInfo(" Part Number - cli match master. ")
                self.flag2 = 1
                break
        for a in self.transceiver:
            if self.cli["Revision"] == a:
                self.step.genInfo(" Revision - cli match master. ")
                self.flag3 = 1
                break
        for a in self.transceiver:
            if self.cli["Serial Number"] == a:
                self.step.genInfo(" Serial Number - cli match master. ")
                self.flag4 = 1
                break
        for a in self.transceiver:
            if self.cli["Speed"] == a:
                self.step.genInfo(" Speed - cli match master. ")
                self.flag5 = 1
                break
                
        #self.m1 = re.search('\d+m', self.cli['Length'])
        #if self.m1 != None:
        #    for a in self.transceiver:
        #        if self.m1.group() == a:
        #            self.step.genInfo(" Length - cli match master.")
        #            self.flag6 = 1
        #            break
        self.step.genInfo(" flag1 = %s" % self.flag1)
        self.step.genInfo(" flag2 = %s" % self.flag2)
        #self.step.genInfo(" flag3 = %s" % self.flag3)
        self.step.genInfo(" flag4 = %s" % self.flag4)
        self.step.genInfo(" flag5 = %s" % self.flag5)
        #self.step.genInfo(" flag6 = %s" % self.flag6)                    
        if self.flag1 == 1 and self.flag2 == 1 and self.flag3 == 1 and self.flag4 == 1 and self.flag5 == 1:
            self.step.genInfo(" %s all transceiver cli match master. " % x)
        else:
            raise AssertionError(" one or more transceiver cli not match master.") 
                


    def compare_twan_transceiver_with_master_info_for106108(self, x):
        for key in list(self.TWAN_transceiver_dic1.keys()):
            if key == x:
                self.transceiver = self.TWAN_transceiver_dic1[key]
        
        #self.transceiver = self.transceiver.split(' ')
        self.step.genInfo("Following is TWAN_transceiver_dic1")
        self.step.genInfo(json.dumps(self.transceiver, indent=4))
        
        self.step.genInfo(" \n\n ************************************************** \n\n")
        
        self.cli = self.tranceiver_interface_detail(x)
        #self.m3 = re.search('is unknown or',self.cli)
        #if self.m3 != None:
        #    return (" No such interface or does not have transceiver ") 
            
        self.step.genInfo("Following is cli output - %s" % x)
        self.step.genInfo(json.dumps(self.cli,indent=4))
        self.flag1 = 0
        self.flag2 = 0
        self.flag3 = 0
        self.flag4 = 0
        self.flag5 = 0
        self.flag6 = 0
        for a in self.transceiver:
            if self.cli['Type'] == a:
                self.step.genInfo(" Type - cli match master.")
                self.flag1 = 1
                break
        for a in self.transceiver:
            if self.cli['Part Number'] == a:
                self.step.genInfo(" Part Number - cli match master. ")
                self.flag2 = 1
                break
        for a in self.transceiver:
            if self.cli["Revision"] == a:
                self.step.genInfo(" Revision - cli match master. ")
                self.flag3 = 1
                break
        for a in self.transceiver:
            if self.cli["Serial Number"] == a:
                self.step.genInfo(" Serial Number - cli match master. ")
                self.flag4 = 1
                break
        for a in self.transceiver:
            if self.cli["Speed"] == a:
                self.step.genInfo(" Speed - cli match master. ")
                self.flag5 = 1
                break
                
        #self.m1 = re.search('\d+m', self.cli['Length'])
        #if self.m1 != None:
        #    for a in self.transceiver:
        #        if self.m1.group() == a:
        #            self.step.genInfo(" Length - cli match master.")
        #            self.flag6 = 1
        #            break
        
        self.step.genInfo(" flag1 = %s" % self.flag1)
        self.step.genInfo(" flag2 = %s" % self.flag2)
        self.step.genInfo(" flag3 = %s" % self.flag3)
        self.step.genInfo(" flag4 = %s" % self.flag4)
        self.step.genInfo(" flag5 = %s" % self.flag5)
        #self.step.genInfo(" flag6 = %s" % self.flag6)        
        if self.flag1 == 1 and self.flag2 == 1 and self.flag3 and self.flag4 == 1 and self.flag5 == 1:
            self.step.genInfo(" %s all transceiver cli match master. " % x)
        else:
            raise AssertionError(" one or more transceiver cli not match master.")                 




    def compare_tlan_transceiver_with_master_info(self, x):
        for key in list(self.TLAN_transceiver_dic1.keys()):
            if key == x:
                self.transceiver = self.TLAN_transceiver_dic1[key]
        
        self.transceiver = self.transceiver.split(' ')
        self.step.genInfo(json.dumps(self.transceiver, indent=4))
        
        self.step.genInfo(" \n\n ************************************************** \n\n")
        
        self.cli = self.tranceiver_interface_detail(x)
        self.step.genInfo(json.dumps(self.cli,indent=4))
        
        self.flag1 = 0
        self.flag2 = 0
        self.flag3 = 0
        self.flag4 = 0
        self.flag5 = 0
        self.flag6 = 0
        for a in self.transceiver:
            if self.cli['Type'] == a:
                self.step.genInfo(" Type - cli match master.")
                self.flag1 = 1
                break
        for a in self.transceiver:
            if self.cli['Part Number'] == a:
                self.step.genInfo(" Part Number - cli match master. ")
                self.flag2 = 1
                break
        #for a in self.transceiver:
        #    if self.cli["Revision"] == a:
        #        self.step.genInfo(" Revision - cli match master. ")
        #        self.flag3 = 1
        #        break
        for a in self.transceiver:
            if self.cli["Serial Number"] == a:
                self.step.genInfo(" Serial Number - cli match master. ")
                self.flag4 = 1
                break
        for a in self.transceiver:
            if self.cli["Speed"] == a:
                self.step.genInfo(" Speed - cli match master. ")
                self.flag5 = 1
                break
                
        #self.m1 = re.search('\d+m', self.cli['Length'])
        #if self.m1 != None:
        #    for a in self.transceiver:
        #        if self.m1.group() == a:
        #            self.step.genInfo(" Length - cli match master.")
        #            self.flag6 = 1
        #            break

        self.step.genInfo(" flag1 = %s" % self.flag1)
        self.step.genInfo(" flag2 = %s" % self.flag2)
        #self.step.genInfo(" flag3 = %s" % self.flag3)
        self.step.genInfo(" flag4 = %s" % self.flag4)
        self.step.genInfo(" flag5 = %s" % self.flag5)
        #self.step.genInfo(" flag6 = %s" % self.flag6)                    
        if self.flag1 == 1 and self.flag2 == 1 and self.flag4 == 1 and self.flag5 == 1:
            self.step.genInfo(" %s all transceiver cli match master. " % x)
        else:
            raise AssertionError(" one or more transceiver cli not match master.") 



    def compare_tlan_transceiver_with_master_info_for106108(self, x):
        for key in list(self.TLAN_transceiver_dic1.keys()):
            if key == x:
                self.transceiver = self.TLAN_transceiver_dic1[key]
        
        #self.transceiver = self.transceiver.split(' ')
        self.step.genInfo(json.dumps(self.transceiver, indent=4))
        
        self.step.genInfo(" \n\n ************************************************** \n\n")
        
        self.cli = self.tranceiver_interface_detail(x)
        if self.cli == None:
            return
        self.step.genInfo(json.dumps(self.cli,indent=4))
        
        self.flag1 = 0
        self.flag2 = 0
        self.flag3 = 0
        self.flag4 = 0
        self.flag5 = 0
        self.flag6 = 0
        for a in self.transceiver:
            if self.cli['Type'] == a:
                self.step.genInfo(" Type - cli match master.")
                self.flag1 = 1
                break
        for a in self.transceiver:
            if self.cli['Part Number'] == a:
                self.step.genInfo(" Part Number - cli match master. ")
                self.flag2 = 1
                break
        #for a in self.transceiver:
        #    if self.cli["Revision"] == a:
        #        self.step.genInfo(" Revision - cli match master. ")
        #        self.flag3 = 1
        #        break
        for a in self.transceiver:
            if self.cli["Serial Number"] == a:
                self.step.genInfo(" Serial Number - cli match master. ")
                self.flag4 = 1
                break
        for a in self.transceiver:
            if self.cli["Speed"] == a:
                self.step.genInfo(" Speed - cli match master. ")
                self.flag5 = 1
                break
                
        #self.m1 = re.search('\d+m', self.cli['Length'])
        #if self.m1 != None:
        #    for a in self.transceiver:
        #        if self.m1.group() == a:
        #            self.step.genInfo(" Length - cli match master.")
        #            self.flag6 = 1
        #            break
        self.step.genInfo(" flag1 = %s" % self.flag1)
        self.step.genInfo(" flag2 = %s" % self.flag2)
        #self.step.genInfo(" flag3 = %s" % self.flag3)
        self.step.genInfo(" flag4 = %s" % self.flag4)
        self.step.genInfo(" flag5 = %s" % self.flag5)
        #self.step.genInfo(" flag6 = %s" % self.flag6)                    
        if self.flag1 == 1 and self.flag2 == 1 and self.flag4 == 1 and self.flag5 == 1:
            self.step.genInfo(" %s all transceiver cli match master. " % x)
        else:
            raise AssertionError(" one or more transceiver cli not match master.") 




    def map_interface_mac_ip_with_master_info(self, spnum, intf):    
        #applianceCliToShell(self.spsessions[spnum])  
        for key in list(self.All_interface_ip_mac_dic1.keys()):
            if key == intf:
                self.ipM = self.All_interface_ip_mac_dic1[key][0]
                self.macM = self.All_interface_ip_mac_dic1[key][1]
        
        self.out2 = self.spsessions[0].execute("show interface %s" % intf)          
        self.m1 = re.search('HW address:\s+(.*)', self.out2)
        if self.m1 != None:
            self.mac = self.m1.group(1)
            self.mac2 = self.mac.replace("\r","")
            if self.mac2 == self.macM:
                self.step.genInfo(" %s mac matches the master info. " % intf)
            else:
                self.step.genInfo(" %s mac not match the master info. " % intf)
                raise AssertionError(" mac not match the master info. ")
                    
        self.out3 = self.spsessions[0].execute("show interface %s" % intf)
        self.m2 = re.search('IPv4 address:\s+(.*)', self.out3)
        self.out30 = self.spsessions[0].execute("show interface %s" % intf)
        self.m20 = re.search('IP address:\s+(.*)', self.out30)
        if self.m2 != None and self.m20 == None:
            self.ipa = self.m2.group(1)
            self.ipa2 = self.ipa.replace("\r","")
            if self.ipa2 == self.ipM:
                self.step.genInfo(" %s ip address matches the master info. " % intf)
            else:
                self.step.genInfo(" %s ip address not match the master info. " % intf)
                raise AssertionError(" ip address not match the master info. ")           
        elif self.m2 == None and self.m20 != None:
            self.ipa = self.m20.group(1)
            self.ipa2 = self.ipa.replace("\r","")
            if self.ipa2 == self.ipM:
                self.step.genInfo(" %s ip address matches the master info. " % intf)
            else:
                self.step.genInfo(" %s ip address not match the master info. " % intf)
                raise AssertionError(" ip address not match the master info. ")
    
    

    def which_interface(self, interface):
        self.step.genInfo(" pass in the interface = %s " % interface)
        if interface == self.twan0[0]:
            return self.twan0     
        elif interface == self.twan1[0]:
            return self.twan1
        elif interface == self.twan2[0]:
            return self.twan2

        elif interface == self.tlan0[0]:
            return self.tlan0     
        elif interface == self.tlan1[0]:
            return self.tlan1
        elif interface == self.tlan2[0]:
            return self.tlan2            


        elif interface == self.wan0[0]:
            return self.wan0     
        elif interface == self.wan1[0]:
            return self.wan1
        elif interface == self.wan2[0]:
            return self.wan2

        elif interface == self.lan0[0]:
            return self.lan0     
        elif interface == self.lan1[0]:
            return self.lan1
        elif interface == self.lan2[0]:
            return self.lan2           

        elif interface == self.mgmt1All[0]:
            return self.mgmt1All
        elif interface == self.mgmt0All[0]:
            return self.mgmt0All

    def check_wan_mac_and_other_things_with_vlan_2200(self, interf):
        interf2200 = interf+'.2200'
        for key in list(self.wan_mac_dic1.keys()):
            if interf == key:
                self.mgmt0_cliout = self.show_interface(0,interf2200)
                self.step.genInfo(" cliout")
                self.step.genInfo(self.mgmt0_cliout)
                self.m1 = re.search(r'^([0-9A-F]{1,2})\:([0-9A-F]{1,2})\:([0-9A-F]{1,2})\:([0-9A-F]{1,2})\:([0-9A-F]{1,2})\:([0-9A-F]{1,2})$', self.mgmt0_cliout[0])
                if self.m1 != None: 
                    self.step.genInfo(" wan_mac_dic1[%s] = %s" % (key,self.wan_mac_dic1[key]))
                    self.step.genInfo("m1 group = %s" % self.m1.group())
                    if self.wan_mac_dic1[key] == self.m1.group():
                        self.step.genInfo(" %s mac Show interface match master info" % interf)
                    else:
                        raise AssertionError(" mac Show interface Not match master info")



    def check_lan_mac_and_other_things_with_vlan_2200(self, interf):
        interf = interf+'.2200'
        for key in list(self.lan_mac_dic1.keys()):
            if interf == key:
                self.mgmt0_cliout = self.show_interface(0,interf2200)
                self.m1 = re.search(r'^([0-9A-F]{1,2})\:([0-9A-F]{1,2})\:([0-9A-F]{1,2})\:([0-9A-F]{1,2})\:([0-9A-F]{1,2})\:([0-9A-F]{1,2})$', self.mgmt0_cliout[0])
                if self.m1 != None: 
                    if self.lan_mac_dic1[key] == self.m1.group():
                        self.step.genInfo(" %s mac Show interface match master info" % interf)
                    else:
                        raise AssertionError(" mac Show interface Not match master info")         
        
        
    def check_twan_mac_and_other_things_with_vlan_2200(self, interf):
        interf = interf+'.2200'    
        for key in list(self.twan_mac_dic1.keys()):
            if interf == key:
                self.mgmt0_cliout = self.show_interface(0,interf2200)
                self.m1 = re.search(r'^([0-9A-F]{1,2})\:([0-9A-F]{1,2})\:([0-9A-F]{1,2})\:([0-9A-F]{1,2})\:([0-9A-F]{1,2})\:([0-9A-F]{1,2})$', self.mgmt0_cliout[0])
                if self.m1 != None: 
                    if self.twan_mac_dic1[key] == self.m1.group():
                        self.step.genInfo(" %s mac Show interface match master info" % interf)
                    else:
                        raise AssertionError(" mac Show interface Not match master info")




    def check_tlan_mac_and_other_things_with_vlan_2200(self, interf):
        interf2200 = interf+'.2200'
        for key in list(self.tlan_mac_dic1.keys()):
            if interf == key:
                self.mgmt0_cliout = self.show_interface(0,interf2200)
                self.m1 = re.search(r'^([0-9A-F]{1,2})\:([0-9A-F]{1,2})\:([0-9A-F]{1,2})\:([0-9A-F]{1,2})\:([0-9A-F]{1,2})\:([0-9A-F]{1,2})$', self.mgmt0_cliout[0])
                if self.m1 != None: 
                    if self.tlan_mac_dic1[key] == self.m1.group():
                        self.step.genInfo(" %s mac Show interface match master info" % interf)
                    else:
                        raise AssertionError(" mac Show interface Not match master info")




    def check_interface_there(self, spnum, x):
    
        #spnum = 0       
        self.out1 = self.spsessions[0].execute("show interface %s" % x)
        self.step.genInfo(" ======================= ")
        self.step.genInfo(self.out1)
        self.len1 = len(self.out1)
        self.step.genInfo(self.len1)
        self.m1 = re.search(r'Unknown interface', self.out1)
        if self.m1 == None and self.len1 > 100:
            self.step.genInfo(" Found interface %s " % x)
            self.step.genInfo(" ======================= ") 
        else:
            self.step.genInfo(" NOT find interface %s " % x)
            raise AssertionError(" NOT find interface ")
   

    def check_mac_match_master_info(self): 
       
        if self.onlytwan_long != 0:        
            for x in self.onlytwan:
                for key in list(self.twan_mac_dic1.keys()):
                    if x == key:
                        self.mgmt0_cliout = self.show_interface(0,x)
                        self.m1 = re.search(r'^([0-9A-F]{1,2})\:([0-9A-F]{1,2})\:([0-9A-F]{1,2})\:([0-9A-F]{1,2})\:([0-9A-F]{1,2})\:([0-9A-F]{1,2})$', self.mgmt0_cliout[0])
                        if self.m1 != None: 
                            if self.twan_mac_dic1[key] == self.m1.group():
                                self.step.genInfo(" %s mac Show interface match master info" % x)
                            else:
                                raise AssertionError(" mac Show interface Not match master info")
                                
                                
        if len(self.onlywan) != 0 and (self.is10106 == 'yes' or self.is10108 == 'yes'):        
            for x in self.onlywan:
                for key in list(self.twan_mac_dic1.keys()):
                    if x == key:
                        self.mgmt0_cliout = self.show_interface(0,x)
                        self.m1 = re.search(r'^([0-9A-F]{1,2})\:([0-9A-F]{1,2})\:([0-9A-F]{1,2})\:([0-9A-F]{1,2})\:([0-9A-F]{1,2})\:([0-9A-F]{1,2})$', self.mgmt0_cliout[0])
                        if self.m1 != None: 
                            if self.twan_mac_dic1[key] == self.m1.group():
                                self.step.genInfo(" %s mac Show interface match master info" % x)
                            else:
                                raise AssertionError(" mac Show interface Not match master info")                                
        
  
        if self.onlytlan_long > 0:        
            for x in self.onlytlan:
                for key in list(self.tlan_mac_dic1.keys()):
                    if x == key:
                        self.mgmt0_cliout = self.show_interface(0,x)
                        self.m1 = re.search(r'^([0-9A-F]{1,2})\:([0-9A-F]{1,2})\:([0-9A-F]{1,2})\:([0-9A-F]{1,2})\:([0-9A-F]{1,2})\:([0-9A-F]{1,2})$', self.mgmt0_cliout[0])
                        if self.m1 != None: 
                            if self.tlan_mac_dic1[key] == self.m1.group():
                                self.step.genInfo(" %s mac Show interface match master info" % x)
                            else:
                                raise AssertionError(" mac Show interface Not match master info")

        if len(self.onlylan) > 0 and (self.is10106 == 'yes' or self.is10108 == 'yes'):        
            for x in self.onlylan:
                for key in list(self.tlan_mac_dic1.keys()):
                    if x == key:
                        self.mgmt0_cliout = self.show_interface(0,x)
                        self.m1 = re.search(r'^([0-9A-F]{1,2})\:([0-9A-F]{1,2})\:([0-9A-F]{1,2})\:([0-9A-F]{1,2})\:([0-9A-F]{1,2})\:([0-9A-F]{1,2})$', self.mgmt0_cliout[0])
                        if self.m1 != None: 
                            if self.tlan_mac_dic1[key] == self.m1.group():
                                self.step.genInfo(" %s mac Show interface match master info" % x)
                            else:
                                raise AssertionError(" mac Show interface Not match master info")
                                
        if self.justwan_long > 0: 
            for x in self.justwan:
                for key in list(self.wan_mac_dic1.keys()):
                    if x == key:
                        self.mgmt0_cliout = self.show_interface(0,x)
                        self.m1 = re.search(r'^([0-9A-F]{1,2})\:([0-9A-F]{1,2})\:([0-9A-F]{1,2})\:([0-9A-F]{1,2})\:([0-9A-F]{1,2})\:([0-9A-F]{1,2})$', self.mgmt0_cliout[0])
                        if self.m1 != None: 
                            if self.wan_mac_dic1[key] == self.m1.group():
                                self.step.genInfo(" %s mac Show interface match master info" % x)
                            else:
                                raise AssertionError(" mac Show interface Not match master info")

        if self.justlan_long > 0:
            for x in self.justlan:
                for key in list(self.lan_mac_dic1.keys()):
                    if x == key:
                        self.mgmt0_cliout = self.show_interface(0,x)
                        self.m1 = re.search(r'^([0-9A-F]{1,2})\:([0-9A-F]{1,2})\:([0-9A-F]{1,2})\:([0-9A-F]{1,2})\:([0-9A-F]{1,2})\:([0-9A-F]{1,2})$', self.mgmt0_cliout[0])
                        if self.m1 != None: 
                            if self.lan_mac_dic1[key] == self.m1.group():
                                self.step.genInfo(" %s mac Show interface match master info" % x)
                            else:
                                raise AssertionError(" mac Show interface Not match master info")                            
    
        
        if self.no_mgmt1 == "no":
            for key in list(self.mgmt1_mac_dic1.keys()):
                if key == "mgmt1":
                    self.mgmt0_cliout = self.show_interface(0,"mgmt1")
                    self.m1 = re.search(r'^([0-9A-F]{1,2})\:([0-9A-F]{1,2})\:([0-9A-F]{1,2})\:([0-9A-F]{1,2})\:([0-9A-F]{1,2})\:([0-9A-F]{1,2})$', self.mgmt0_cliout[0])
                    if self.m1 != None: 
                        if self.mgmt1_mac_dic1[key] == self.m1.group():
                            self.step.genInfo(" mgmt1 mac Show interface match master info")
                        else:
                            raise AssertionError(" mac Show interface Not match master info")             
        
        '''
        for key in self.mgmt0_mac_dic1.keys():
            if key == "mgmt0":
                self.mgmt0_cliout = self.show_interface(0,"mgmt0")
                self.m1 = re.search(r'^([0-9A-F]{1,2})\:([0-9A-F]{1,2})\:([0-9A-F]{1,2})\:([0-9A-F]{1,2})\:([0-9A-F]{1,2})\:([0-9A-F]{1,2})$', self.mgmt0_cliout[0])
                if self.m1 != None: 
                    if self.mgmt0_mac_dic1[key] == self.m1.group():
                        self.step.genInfo(" mgmt0 mac Show interface match master info")
                    else:
                        raise AssertionError(" mac Show interface Not match master info")          
        '''
        
        
        
    def settingLog_CLI(self):
        #pass
        #self.spsessions[0].execute("logging local info")
        self.spsessions[0].execute("logging local notice")

    def webui_hasdisk_smart(self, disknum):
        self.mr = applianceGetBySp(RestURL.DISKS, self.sps[0])
        self.step.genInfo(json.dumps(self.mr, indent=4)) 
        self.gotit1 = self.mr["disks"][disknum]["smart"]  
        return self.gotit1        



    def webui_hasdisk_allID_only(self, disknum):
        self.webui_allid = []
        self.mr = applianceGetBySp(RestURL.DISKS, self.sps[0])
        self.step.genInfo(json.dumps(self.mr, indent=4)) 
        self.gotit1 = self.mr["disks"][disknum]["smart"]        
        for key in list(self.gotit1.keys()):
            self.webui_allid.append(key)
        self.step.genInfo(" ==== webui_hasdisk_allID ==== ")
        self.step.genInfo(self.webui_allid)
        


    def show_disk_SmartData(self, disknum):
        
        self.d1 = {}
        self.getallid = []
        self.out1 = self.spsessions[0].execute("show system disk brief")
        self.out2 = self.out1.split('\n')
        self.step.genInfo(self.out2)
        self.out3 = []
        for a in self.out2:
            b = a.replace('\r','')
            self.out3.append(b)
        self.step.genInfo(self.out3)
        
        self.out4 = self.out3[3::]
        self.step.genInfo("out4 = %s" % self.out4)
        return self.out4


    def get_total_disk_number(self):
        #######################################################
        # Getting appliance how many disks
        self.mr = applianceGetBySp(RestURL.DISKS, self.sps[0])
        self.step.genInfo(json.dumps(self.mr, indent=4))
        akey = []
        for key in list(self.mr.keys()):
            if key == "disks":
                self.adisk = self.mr[key]
                break
        for key in list(self.adisk.keys()):
            akey.append(key)
        self.step.genInfo(akey)  
        return akey


    def has_disk_inside(self, akey):
        hasdisk = []
        self.mr = applianceGetBySp(RestURL.DISKS, self.sps[0])
        self.step.genInfo(json.dumps(self.mr, indent=4))
        for z in akey:
            if self.mr["disks"][z]["status"] == "OK" and self.mr["disks"][z]["pair"] != -1:
                hasdisk.append(z)
            else:
                pass
        self.step.genInfo(hasdisk)
        return hasdisk        


    def compare_webui_showDiskBrief(self, hasdisk):     
        for x in hasdisk:
            y = int(x)
            self.mr = applianceGetBySp(RestURL.DISKS, self.sps[0])
            self.step.genInfo(json.dumps(self.mr, indent=4))
            
            self.disknum, self.pair = self.showDiskBrief_pair(y)
            self.step.genInfo(" Disk cli = %s" % self.disknum)
            self.step.genInfo(" Pair cli = %s" % self.pair)
            self.step.genInfo(" mr['disks'][x]['pair'] = %s" % self.mr["disks"][x]["pair"])
            self.pair = int(self.pair)
            if self.mr["disks"][x]["pair"] == self.pair: 
                self.step.genInfo(" Webui disk %s pair %s, webui and cli output are the same. " % (x, self.pair))
                flag1 = 1
            else:
                raise AssertionError(" Webui disk %s pair %s, webui and cli output are NOT the same. " % (x, self.pair))






    def compare_showDisk_webui(self, hasdisk, cliShow):
        for x in hasdisk:
            self.mr = applianceGetBySp(RestURL.DISKS, self.sps[0])
            self.step.genInfo(json.dumps(self.mr, indent=4))
            if self.mr["disks"][x]["status"] == cliShow["Disk ID %s" % x]["Status"]:
                self.step.genInfo(" Webui status same as show disk cli status. ")
            else:
                self.step.genInfo(" Webui status NOT same as show disk cli status. ")
            if self.mr["disks"][x]["serial_num"] == cliShow["Disk ID %s" % x]["Serial Number"]:
                self.step.genInfo(" Webui and show disk cli serial number are the same. ")
            else:
                self.step.genInfo(" Webui and show disk cli serial number are not the same ")
            if self.mr["disks"][x]["is_removable"] == True and cliShow["Disk ID %s" % x]["Removable"] == "yes":
                self.step.genInfo(" Webui and show disk cli removable are the same ")
            else:
                self.step.genInfo(" Webui and show disk cli removable are not the same ")
            if self.mr["disks"][x]["percent_complete"] == cliShow["Disk ID %s" % x]["Complete"]:
                self.step.genInfo(" Webui and show disk cli complete are the same. ")
            else:
                self.step.genInfo(" Webui and show disk cli complete are not the same. ")
            if self.mr["disks"][x]["size"] == cliShow["Disk ID %s" % x]["Size"]:
                self.step.genInfo(" Webui and show disk cli size are the same. ")
            else:
                self.step.genInfo(" Webui and show disk cli size are not the same. ")


    def compare_showDisk_showDiskBrief_Status_when_disk_out(self, hasdisk, cliShow):
        for x in hasdisk:
            x1 = int(x) + 3
            self.briefStatus = self.spsessions[0].execute("show system disk brief")
            self.step.genInfo(" The show system disk brief %s status = %s" % (x, self.briefStatus))
            self.webuiStatus = cliShow["Disk ID %s" % x]["Status"]
            self.step.genInfo(" The WEBUI %s status = %s" % (x, self.webuiStatus))
            if self.briefStatus == cliShow["Disk ID %s" % x]["Status"]:
                self.step.genInfo(" CLI show system disk brief and show system disk STATUS match. ")
            else:
                self.step.genInfo(" CLI show system disk brief and show system disk STATUS Do NOT match. ")
                raise AssertionError(" CLI show system disk brief and show system disk STATUS Do NOT match. ")


    def showDiskBrief_pair(self, num):      
        self.a1 = self.spsessions[0].execute("sh system disk brief")
        self.out2 = self.out1.split('\n')
        self.step.genInfo(self.out2)
        self.out3 = []
        for a in self.out2:
            b = a.replace('\r','')
            self.out3.append(b)
        self.step.genInfo(self.out3)
        
        self.out4 = self.out3[3::]
        self.step.genInfo("out4 = %s" % self.out4)        
        self.disknum = self.out4[1]
        self.pair = self.out4[2]
        return self.disknum, self.pair
        


    def compare_showDisk_showDiskBrief_Status(self, hasdisk, cliShow):
        for x in hasdisk:
            x1 = int(x) + 3
            self.briefStatus = self.spsessions[0].execute("show system disk brief")
            self.step.genInfo(" The show system disk brief %s status = %s" % (x, self.briefStatus))
            
            if self.briefStatus == cliShow["Disk ID %s" % x]["Status"]:
                self.step.genInfo(" CLI show system disk brief and show system disk STATUS match. ")
            else:
                self.step.genInfo(" CLI show system disk brief and show system disk STATUS Do NOT match. ")
                raise AssertionError(" CLI show system disk brief and show system disk STATUS Do NOT match. ")


    def compare_showDisk_showDiskBrief_Removable_when_disk_out(self, hasdisk, cliShow):
        for x in hasdisk:
            x1 = int(x) + 3
            self.briefStatus = self.spsessions[0].execute("show system disk")
            self.step.genInfo(" The show system disk brief %s removable = %s" % (x, self.briefStatus))
            if self.briefStatus == cliShow["Disk ID %s" % x]["Removable"]:
                self.step.genInfo(" CLI show system disk brief and show system disk REMOVABLE match. ")
            else:
                self.step.genInfo(" CLI show system disk brief and show system disk REMOVABLE Do NOT match. ")
                raise AssertionError(" CLI show system disk brief and show system disk REMOVABLE Do NOT match. ")





    def compare_showDisk_showDiskBrief_Removable(self, hasdisk, cliShow):
        for x in hasdisk:
            x1 = int(x) + 3
            self.briefStatus = self.spsessions[0].execute("show system disk brief")
            self.step.genInfo(" The show system disk brief %s removable = %s" % (x, self.briefStatus))
            if self.briefStatus == cliShow["Disk ID %s" % x]["Removable"]:
                self.step.genInfo(" CLI show system disk brief and show system disk REMOVABLE match. ")
            else:
                self.step.genInfo(" CLI show system disk brief and show system disk REMOVABLE Do NOT match. ")
                raise AssertionError(" CLI show system disk brief and show system disk REMOVABLE Do NOT match. ")






    def show_disk(self, hasdisk):
        cliShow = {}
        self.out1 = self.spsessions[0].execute("show system disk brief")
        self.out2 = self.out1.split('\n')
        self.step.genInfo(self.out2)
        self.out3 = []
        for a in self.out2:
            b = a.replace("\r","")
            self.out3.append(b)
           
        self.step.genInfo(self.out3)
        self.step.genInfo(" ***** ")
        #for c in self.out3:
        #    self.step.genInfo(c)
        #self.step.genInfo(self.out3[3])
        self.out4 = self.out3[3::]
        self.step.genInfo(self.out4) 
        return self.out4


            
    def check_ports(self):
        for x in self.intf10:
        #for x in self.intf30Mgmt1:
            self.cliout = self.show_interface_1(0, x)           
        #self.step.genInfo(" ==== ** ==== /")
        #self.step.genInfo(json.dumps(self.cliout, indent=4))    
            if self.cliout[5] == "yes" and self.cliout[6] == "yes":
                self.step.genInfo(" %s admin up, link up " % x)
            else:
                self.step.genInfo(" %s admin not up or link not up, or both not up " % x)
                raise AssertionError(" Admin Not UP, Link Not UP. ")            

            
            

    def get_mgmt0_mgmt1_ip(self):
        self.mr = applianceGetBySp(RestURL.NETWORK_ROUTES, self.sps[0])
        #self.step.genInfo(json.dumps(self.mr,indent=4))
        flag1 = 0
        flag2 = 0
        flag3 = 0
        flag4 = 0
        for key in list(self.mr.keys()):
            if key == "mgmtIfs":
                self.gotit = self.mr[key]
                break
        for y1 in self.gotit:
            #self.step.genInfo(y)
            #self.step.genInfo(" ======================= ")
            for key in list(y1.keys()):
                if key == "ifname":
                    if y1[key] == "mgmt0":
                        self.gotmgmt0 = y1
                    elif y1[key] == "mgmt1":
                        self.gotmgmt1 = y1    
        for key in list(self.gotmgmt0.keys()):
            if key == "ipaddr":
                self.mgmt0_ip = self.gotmgmt0[key]
                flag0 = 1
            elif key == "ipmask":
                self.mgmt0_mask = self.gotmgmt0[key]  
                flag1 = 1
        for key in list(self.gotmgmt1.keys()):
            if key == "ipaddr":
                self.mgmt1_ip = self.gotmgmt1[key]
                flag2 = 1
            elif key == "ipmask":
                self.mgmt1_mask = self.gotmgmt1[key]   
                flag3 = 1
                
        if flag0 != 0 and flag1 != 0 and flag2 != 0 and flag3 != 0:             
            self.step.genInfo("mgmt0 ip = %s" % self.mgmt0_ip)
            self.step.genInfo("mgmt0 mask = %s"% self.mgmt0_mask)
            self.step.genInfo("mgmt1 ip = %s" % self.mgmt1_ip)
            self.step.genInfo("mgmt1 mask = %s" % self.mgmt1_mask)
            return self.mgmt0_ip, self.mgmt0_mask, self.mgmt1_ip, self.mgmt1_mask
        else:
            raise AssertionError(" Can not find mgmt0 ip or mgmt1 ip or mgmt0 mask or mgmt1 mask or all. ")
        
        
        

    def get_management_routes(self):
        self.mr = applianceGetBySp(RestURL.NETWORK_ROUTES, self.sps[0])
        #self.step.genInfo(json.dumps(self.mr,indent=4))
        self.defaultmgmt0 = []
        for key in list(self.mr.keys()):
            if key == "mgmt":
                self.gotit = self.mr[key]
                break
        for y in self.gotit:
            #self.step.genInfo(y)
            #self.step.genInfo(" ======================= ")
            for key in list(y.keys()):
                if key == "ifname":
                    if y[key] == "mgmt0":
                        self.defaultmgmt0.append(y)
        #self.step.genInfo(self.defaultmgmt0)
        return self.defaultmgmt0

   
    def check_default_Mgmt0_route(self, out1):
        for y1 in out1:
            for key in list(y1.keys()):
                if key == "nexthop":
                    if y1[key] == self.mgmt0_nexthop:
                        self.gotit = y1
        return y1
   
   
    def compare_cli_UI(self, x):
        self.step.genStep(" %s compare interface status of cli and UI. " % x)
        self.mgmt1_cliout = self.show_interface_1(0, x)
        self.step.genInfo(self.mgmt1_cliout)
        self.step.genStep(" %s interface %s " % (self.sp_names[0], x))
        self.gms_mgmt1 = self.getApplianceInterfaceUI(x)
        if self.mgmt1_cliout[0] == self.gms_mgmt1['mac']:
            self.step.genInfo(" %s cli mac and UI mac are the same. " % x)
        else:
            self.step.genInfo(" %s cli mac and UI mac are not the same. " % x)
            raise AssertionError("  cli mac and UI mac are not the same. ")
        
        if self.mgmt1_cliout[1] == self.gms_mgmt1['ipv4']:
            self.step.genInfo(" %s cli ip and UI ip are the same. " % x)
        else:
            self.step.genInfo(" %s cli ip and UI ip are not the same. " % x)
            raise AssertionError("  cli ip and UI ip are not the same. ")
        
        if x != "mgmt1":
            self.m1 = re.search(r'%s' % self.mgmt1_cliout[2], self.gms_mgmt1['speed'])
            self.step.genInfo(" cli speed = %s" % self.mgmt1_cliout[2])
            self.step.genInfo(" gms speed = %s" % self.gms_mgmt1['speed'])
            if self.m1 != None or self.gms_mgmt1['speed'] == self.mgmt1_cliout[2]:
            #if self.mgmt1_cliout[2] == self.gms_mgmt1['speed']:
                self.step.genInfo(" %s cli speed and UI speed are the same. " % x)
            else:
                self.step.genInfo(" %s cli speed and UI speed are not the same. " % x)
                raise AssertionError("  cli speed and UI speed are not the same. ")   
        elif x == "mgmt1":
            if self.mgmt1_cliout[2] == self.gms_mgmt1['speed']:
                self.step.genInfo(" %s cli speed and UI speed are the same. " % x)
            else:
                self.step.genInfo(" %s cli speed and UI speed are not the same. " % x)
                raise AssertionError("  cli speed and UI speed are not the same. ")                   
        
        if x != "mgmt1":
            self.m2 = re.search(r'%s' % self.mgmt1_cliout[3], self.gms_mgmt1['duplex'])
            self.step.genInfo(" cli duplex = %s" % self.mgmt1_cliout[3])
            self.step.genInfo(" gms duplex = %s" % self.gms_mgmt1['duplex'])
            if self.m2 != None or self.gms_mgmt1['duplex'] == self.mgmt1_cliout[3]:
            #if self.mgmt1_cliout[3] == self.gms_mgmt1['duplex']:
                self.step.genInfo(" %s cli duplex and UI duplex are the same. " % x)
            else:
                self.step.genInfo(" %s cli duplex and UI duplex are not the same. " % x)
                raise AssertionError("  cli duplex and UI duplex are not the same. ")  
        elif x == "mgmt1":
            if self.mgmt1_cliout[3] == self.gms_mgmt1['duplex']:
                self.step.genInfo(" %s cli duplex and UI duplex are the same. " % x)
            else:
                self.step.genInfo(" %s cli duplex and UI duplex are not the same. " % x)
                raise AssertionError("  cli duplex and UI duplex are not the same. ")                                      
        
        if int(self.mgmt1_cliout[4]) == self.gms_mgmt1['mtu']:
            self.step.genInfo(" %s cli mtu and UI mtu are the same. " % x)
        else:
            self.step.genInfo(" %s cli mtu and UI mtu are not the same. " % x)
            raise AssertionError("  cli mtu and UI mtu are not the same. ")            
       
        if self.mgmt1_cliout[5] == "yes" and self.gms_mgmt1['admin'] == True:
            self.step.genInfo(" %s cli admin and UI admin are the same. " % x)
        else:
            self.step.genInfo(" %s cli admin and UI admin are not the same. " % x)
            raise AssertionError("  cli admin and UI admin are not the same. ")            
                 
        if self.mgmt1_cliout[6] == "yes" and self.gms_mgmt1['oper'] == True:
            self.step.genInfo(" %s cli link and UI oper are the same. " % x)
        else:
            self.step.genInfo(" %s cli link and UI oper are not the same. " % x)
            raise AssertionError("  cli link and UI oper are not the same. ")      
           

    def compare_cli_UI_mgmt0(self):
        self.step.genStep(" mgmt0 compare interface status of cli and UI. ")
        self.mgmt1_cliout = self.show_interface_1(0, "mgmt0")
        self.step.genInfo(" ========= in test , cli output ============= ")
        self.step.genInfo(self.mgmt1_cliout)
        
        self.gms_mgmt1 = self.getApplianceInterfaceUI("mgmt0")
        self.step.genInfo(" ======== in test , gms output ========== ")
        self.step.genInfo(json.dumps(self.gms_mgmt1,indent=4))
        
        if self.mgmt1_cliout[0] == self.gms_mgmt1['mac']:
            self.step.genInfo(" mgmt0 cli mac and UI mac are the same. ")
        else:
            self.step.genInfo(" mgmt0 cli mac and UI mac are not the same. ")
            raise AssertionError("  cli mac and UI mac are not the same. ")
            
        if self.mgmt1_cliout[1] == self.gms_mgmt1['ipv4']:
            self.step.genInfo(" mgmt0 cli ip and UI ip are the same. ")
        else:
            self.step.genInfo(" mgmt0 cli ip and UI ip are not the same. ")
            raise AssertionError("  cli ip and UI ip are not the same. ")
        
        
        if self.mgmt1_cliout[2] == self.gms_mgmt1['speed']:
            self.step.genInfo(" mgmt0 cli speed and UI speed are the same. ")
        else:
            self.step.genInfo(" mgmt0 cli speed and UI speed are not the same. ")
            raise AssertionError("  cli speed and UI speed are not the same. ")                   
         
                 
        if self.mgmt1_cliout[3] == self.gms_mgmt1['duplex']:
            self.step.genInfo(" mgmt0 cli duplex and UI duplex are the same. ")
        else:
            self.step.genInfo(" mgmt0 cli duplex and UI duplex are not the same. ")
            raise AssertionError("  cli duplex and UI duplex are not the same. ")                                      
            
        if int(self.mgmt1_cliout[4]) == self.gms_mgmt1['mtu']:
            self.step.genInfo(" mgmt0 cli mtu and UI mtu are the same. ")
        else:
            self.step.genInfo(" mgmt0 cli mtu and UI mtu are not the same. ")
            raise AssertionError("  cli mtu and UI mtu are not the same. ")            
           
        if self.mgmt1_cliout[5] == "yes" and self.gms_mgmt1['admin'] == True:
            self.step.genInfo(" mgmt0 cli admin and UI admin are the same. ")
        else:
            self.step.genInfo(" mgmt0 cli admin and UI admin are not the same. ")
            raise AssertionError("  cli admin and UI admin are not the same. ")            
                     
        if self.mgmt1_cliout[6] == "yes" and self.gms_mgmt1['oper'] == True:
            self.step.genInfo(" mgmt0 cli link and UI oper are the same. " )
        else:
            self.step.genInfo(" mgmt0 cli link and UI oper are not the same. ")
            raise AssertionError("  cli link and UI oper are not the same. ")       
    

    def cli_show_interface(self, intface):
        self.out1 = self.spsessions[0].execute('show interface %s' % intface)
        self.out2 = self.out1.split('\n')
        #self.step.genInfo(self.out2)
        for y in self.out2:
            m1 = re.search(r'\s+(Admin up):\s+(\w+)', y)
            if m1 != None:
                self.k1 = m1.group(1)
                self.v1 = m1.group(2)                
            m2 = re.search(r'\s+(Link up):\s+(\w+)', y)
            if m2 != None:
                self.k2 = m2.group(1)
                self.v2 = m2.group(2)                 
            m3 = re.search(r'\s+(IP address):\s+(\d+\.\d+\.\d+\.\d+)', y)
            m30 = re.search(r'\s+(IPv4 address):\s+(\d+\.\d+\.\d+\.\d+)', y)
            if m3 != None:
                self.k3 = m3.group(1)
                self.v3 = m3.group(2)  
            if m30 != None:
                self.k3 = m30.group(1)
                self.v3 = m30.group(2)  

                
            m4 = re.search(r'\s+(Netmask):\s+(\d+\.\d+\.\d+\.\d+)', y)
            if m4 != None:
                self.k4 = m4.group(1)
                self.v4 = m4.group(2)             
            m5 = re.search(r'\s+(Speed):\s+(\d+Mb\/s)', y)
            if m5 != None:
                self.k5 = m5.group(1)
                self.v5 = m5.group(2)             
            m6 = re.search(r'\s+(Duplex):\s+(\w+)', y)
            if m6 != None:
                self.k6 = m6.group(1)
                self.v6 = m6.group(2)             
            m7 = re.search(r'\s+(MTU):\s+(\d+)', y)
            if m7 != None:
                self.k7 = m7.group(1)
                self.v7 = m7.group(2)             
            m8 = re.search(r'\s+(HW address):\s+([0-9a-zA-Z]{2}:[0-9a-zA-Z]{2}:[0-9a-zA-Z]{2}:[0-9a-zA-Z]{2}:[0-9a-zA-Z]{2}:[0-9a-zA-Z]{2})', y)
            if m8 != None:
                self.k8 = m8.group(1)
                self.v8 = m8.group(2)             
        self.intfconfig = {}    
        self.intfconfig[self.k1] = self.v1
        self.intfconfig[self.k2] = self.v2
        self.intfconfig[self.k3] = self.v3
        self.intfconfig[self.k4] = self.v4
        self.intfconfig[self.k5] = self.v5
        self.intfconfig[self.k6] = self.v6
        self.intfconfig[self.k7] = self.v7
        self.intfconfig[self.k8] = self.v8        
        
        self.step.genInfo(json.dumps(self.intfconfig, indent=4)) 
        return self.intfconfig




    def cli_show_interface_config(self, intface):
        self.aout1 = self.spsessions[0].execute("show interface %s config" % intface)
        self.aout2 = self.aout1.split('\n')
        self.step.genInfo(self.aout2)
        self.intfconfig = {}
        for z in self.aout2:
            self.m1 = re.search(r'(Enabled):\s+(\w+)', z)
            if self.m1 != None:
                self.k1 = self.m1.group(1)
                self.v1 = self.m1.group(2)
            self.m2 = re.search(r'(DHCP):\s+(\w+)', z)
            if self.m2 != None:
                self.k2 = self.m2.group(1)
                self.v2 = self.m2.group(2)
            self.m3 = re.search(r'(Speed):\s+(\w+)', z)
            if self.m3 != None:
                self.k3 = self.m3.group(1)
                self.v3 = self.m3.group(2)    
            self.m4 = re.search(r'(Duplex):\s+(\w+)', z)
            if self.m4 != None:
                self.k4 = self.m4.group(1)
                self.v4 = self.m4.group(2)
            self.m5 = re.search(r'(MTU):\s+(\w+)', z)
            if self.m5 != None:
                self.k5 = self.m5.group(1)
                self.v5 = self.m5.group(2)
      
        self.intfconfig[self.k1] = self.v1
        self.intfconfig[self.k2] = self.v2
        self.intfconfig[self.k3] = self.v3
        self.intfconfig[self.k4] = self.v4
        self.intfconfig[self.k5] = self.v5
        self.step.genInfo(json.dumps(self.intfconfig, indent=4))
        return self.intfconfig    
    
    
    
    def get_mgmt1_Interface(self):
        #applianceCliToShell(self.spsessions[0])
        self.out1 = self.spsessions[0].execute("show interface mgmt1")
        #applianceShellToCli(self.spsessions[0]) 
        self.m1 = re.search(r'\d+\.\d+\.\d+\.\d+', self.out1)
        if self.m1 != None:
            self.mgmt1Ip = self.m1.group()
        else:
            raise AssertionError(" Not able to find mgmt1 ip address. ")
        return self.mgmt1Ip
        
    def get_rtr_ip_nexthop(self, intf):
        for key in self.rtrDic1_ipv4_ipv6.keys():
            if key == intf:
                self.v1 = self.rtrDic1_ipv4_ipv6[intf]
                self.step.genInfo(self.v1)
                self.rtr = self.v1[0]
                self.ipa = self.v1[1]
                self.nha = self.v1[2]
                self.step.genInfo(self.rtr)
                self.step.genInfo(self.ipa)
                self.step.genInfo(self.nha)
        return self.rtr, self.ipa, self.nha
                
        
    def get_rtr_ip_nexthop_1(self, intf):
        self.out1 = self.spsessions[0].execute("show interface %s" % x)
        self.step.genInfo(" ======================= ")
        self.step.genInfo(self.out1)
        self.len1 = len(self.out1)
        self.step.genInfo(self.len1)
        self.m1 = re.search(r'Unknown interface', self.out1)
        if self.m1 == None and self.len1 > 100:
            self.step.genInfo(" Found interface %s " % x)
            self.step.genInfo(" ======================= ") 
        else:
            self.step.genInfo(" NOT rtr find interface %s " % x)
            raise AssertionError(" NOT rtr find interface ") 

        for key in self.rtrDic1_ipv4_ipv6.keys():
            if key == intf:
                self.v1 = self.rtrDic1_ipv4_ipv6[intf]
                self.step.genInfo(self.v1)
                self.rtr = self.v1[0]
                self.ipa = self.v1[1]
                self.nha = self.v1[2]
                self.step.genInfo(self.rtr)
                self.step.genInfo(self.ipa)
                self.step.genInfo(self.nha)
        return self.rtr, self.ipa, self.nha        
        
    def get_rtr_ip_nexthop_theOther(self, intf):
        applianceCliToShell(self.spsessions[1])
        
        self.flag1 = 0 
        for a1 in range(10):
            time.sleep(10)
            self.out1 = self.spsessions[1].execute("sc show run full | grep -A 2 'create interface %s'" % intf, timeout=300)
            self.m1 = re.search(r'rtr\d+', self.out1)
            if self.m1 != None:
                self.rtrNum = self.m1.group()
                self.flag1 = 1
                break
                
        if self.flag1 == 0:        
            raise AssertionError(" No rtr number .")
            
        self.flag2 = 0
        for a2 in range(10):
            time.sleep(10)          
            self.out2 = self.spsessions[1].execute("sc show run full | grep '%s ip' | awk '{if(NR == 1) print $0}'" % self.rtrNum, timeout=300)
            self.m2 = re.search(r'ip\s+(\d+\.\d+\.\d+\.\d+).*nexthop\s(\d+\.\d+\.\d+\.\d+)', self.out2)
            if self.m2.group(1) != None:
                self.ip1 = self.m2.group(1)
                self.flag2 = 1
                break
                
                
        if self.flag2 == 0:
            raise AssertionError(" No ip address configed .")
            
        if self.m2.group(2) != None:
            self.nexthop1 = self.m2.group(2)        
        else:
            raise AssertionError(" No nexthop ip . ")                
           
        applianceShellToCli(self.spsessions[1]) 
        return self.rtrNum, self.ip1, self.nexthop1        
        
        
        
    def get_segments(self, detail=True):
        self.step.genInfo("Fetching existing segments ")
        segments = getGmsRestSession(GmsRestURL.VRF_SEGMENTS)
        self.step.genInfo(json.dumps(segments, indent=4))
        if detail is True:
            self.step.genInfo(" return segments.values ")
            self.step.genInfo(json.dumps(list(segments.values()), indent=4))
            return list(segments.values())
        else:  # Return only segment ids
            self.step.genInfo(" return segments.keys ")
            self.step.genInfo(json.dumps(list(segments.keys()), indent=4))
            return list(segments.keys())
        
    def get_segments_name(self, segname):
        found = 0
        self.step.genInfo("Fetching existing segments ")
        segments = getGmsRestSession(GmsRestURL.VRF_SEGMENTS)
        self.step.genInfo(json.dumps(segments, indent=4)) 
        for key in list(segments.keys()):
            sn1 = segments[key]
            for key in list(sn1.keys()):
                if key == "name":
                    if sn1[key] == segname: 
                        found = 1
                        return found
        return found
                                            
        
        
    def get_segment_id(self, segment='Default'):
        segments = self.get_segments(detail=True)
        for seg in segments:
            if seg['name'] == segment:
                return seg['id']
        
        

    def add_segments(self, segments=None):
        self.step.genStep("Adding VRF segments")
        vrf_enabled = getGmsRestSession(GmsRestURL.VRF_ENABLE)
        if vrf_enabled['enable'] is False:
            self.enable_vrf()  # you should not add segments without enabling vrf
        existing_segments = self.get_segments(detail=False)
        #if len(existing_segments) > 1:
        #    self.delete_segments()
        if segments is None:
            segments = self.all_segments
        for seg in segments:
            segment_data = {"name": seg}
            self.step.genInfo("Adding segment %s" % seg)
            postGmsRestSession(GmsRestURL.VRF_SEGMENTS, segment_data)
            self.step.genInfo("Waiting for VRF settings to get pushed to all appliances")
            time.sleep(90)  # waiting for vrf setting to get push to all appliances from orchestrator
        self.step.genInfo("All VRF segments added")

 

    def enable_vrf(self):
        self.step.genStep("Enabling VRF")
        vrf_data = {"enable": True}
        postGmsRestSession(GmsRestURL.VRF_ENABLE, vrf_data)
        self.step.genInfo("Waiting for VRF settings to get pushed to all appliances")
        time.sleep(90) # waiting for vrf setting to get push to all appliances from orchestrator
        self.step.genInfo("VRF Enabled")


    def disable_vrf(self):
        self.step.genStep("Enabling VRF")
        vrf_data = {"enable": False}
        postGmsRestSession(GmsRestURL.VRF_ENABLE, vrf_data)
        self.step.genInfo("Waiting for VRF settings to get pushed to all appliances")
        time.sleep(90) # waiting for vrf setting to get push to all appliances from orchestrator
        self.step.genInfo("VRF Enabled")



    def tranceiver_interface_detail_short(self, interf):
        self.out1 = self.spsessions[0].execute("show transceiver %s detail" % interf)
        self.step.genInfo(self.out1)
        long = len(self.out1)
        self.step.genInfo("long = %s" % long)
        self.m1 = re.search('unknown',self.out1)
        if self.m1 != None or len(self.out1)<90:
            self.step.genInfo(" interface %s does not have transceiver" % interf)
            
        else:
            a1 = self.out1.split('\n')
            self.step.genInfo(a1)
            
            self.step.genInfo(" ====== above a1 ======= ")
        
            a2 = []
            for x in a1:
                x1 = x.replace('\r','')
                a2.append(x1)
            self.step.genInfo(" ====== a2 ===== ")
            self.step.genInfo(a2)
        
            for x in a2:
                self.step.genInfo(x)
                self.step.genInfo("============================= ")
                if x == "Transceiver detail for %s" % interf:
                    self.step.genInfo(" HERE HERE ")
                    tidx1 = a2.index(x)
                    self.step.genInfo("tidx1 = %s " % tidx1)
              
                if x == "Status:":
                    tidx2 = a2.index(x)
                    self.step.genInfo("tidx2 = %s " % tidx2)
                if x == "Alarms:":
                    tidx3 = a2.index(x)  
                    self.step.genInfo(tidx3)                
                    break
            a3 = a2[tidx1:tidx2]
            self.step.genInfo (" ============== a3 ==================== ")
            self.step.genInfo(a3)
        
            trand = {}
            for x in a3:
                m1 = re.search('^\s+(Type)\s+:\s(.*)', x)
                if m1 != None:
                    k1 = m1.group(1)
                    v1 = m1.group(2)
                m2 = re.search('(Part Number)\s+:\s(.*)', x)
                if m2 != None:
                    k2 = m2.group(1)
                    v2 = m2.group(2)
                    self.step.genInfo(k2)
                    self.step.genInfo(v2)
                m3 = re.search('(Revision)\s+:\s(.*)', x)
                if m3 != None:
                    k3 = m3.group(1)
                    v3 = m3.group(2)
                m4 = re.search('(Serial Number)\s+:\s(.*)', x)
                if m4 != None:
                    k4 = m4.group(1)
                    v4 = m4.group(2)
                m5 = re.search('(Serial Number)\s+:\s(.*)', x)
                if m5 != None:
                    k5 = m5.group(1)
                    v5 = m5.group(2)
                m6 = re.search('(Vendor)\s+:\s(.*)', x)
                if m6 != None:
                    k6 = m6.group(1)
                    v6 = m6.group(2)
                m7 = re.search('(Supported)\s+:\s(.*)', x)
                if m7 != None:
                    k7 = m7.group(1)
                    v7 = m7.group(2)
                m8 = re.search('(Form Factor)\s+:\s(.*)', x)
                if m8 != None:
                    k8 = m8.group(1)
                    v8 = m8.group(2)
                m9 = re.search('(Cable Type)\s+:\s(.*)', x)
                if m9 != None:
                    k9 = m9.group(1)
                    v9 = m9.group(2)
                m10 = re.search('(Speed)\s+:\s(.*)', x)
                if m10 != None:
                    k10 = m10.group(1)
                    v10 = m10.group(2)
                m11 = re.search('(Length)\s+:\s(.*)', x)
                if m11 != None:
                    k11 = m11.group(1)
                    v11 = m11.group(2)
                m12 = re.search('(Diagnostics)\s+:\s(.*)', x)
                if m12 != None:
                    k12 = m12.group(1)
                    v12 = m12.group(2)
                m13 = re.search('(Removable)\s+:\s(.*)', x)
                if m13 != None:
                    k13 = m13.group(1)
                    v13 = m13.group(2)
                m14 = re.search('(Connector Type)\s+:\s(.*)', x)
                if m14 != None:
                    k14 = m14.group(1)
                    v14 = m14.group(2)        
                    break
            trand["%s" % k1]="%s" % v1
            trand["%s" % k2]="%s" % v2
            trand["%s" % k3]="%s" % v3
            trand["%s" % k4]="%s" % v4
            trand["%s" % k5]="%s" % v5
            trand["%s" % k6]="%s" % v6
            trand["%s" % k7]="%s" % v7
            trand["%s" % k8]="%s" % v8
            trand["%s" % k9]="%s" % v9
            trand["%s" % k10]="%s" % v10
            trand["%s" % k11]="%s" % v11
            trand["%s" % k12]="%s" % v12
            trand["%s" % k13]="%s" % v13
            trand["%s" % k14]="%s" % v14
            self.step.genInfo(json.dumps(trand, indent=4))  
            return trand        
           

    def tranceiver_interface_detail(self, interf):
        self.out1 = self.spsessions[0].execute("show transceiver %s detail" % interf)
        self.step.genInfo(self.out1)
        long = len(self.out1)
        self.step.genInfo("long = %s" % long)
        self.m1 = re.search(r'unknown',self.out1)
        if self.m1 != None or len(self.out1)<90:
            self.step.genInfo(" interface %s does not have transceiver" % interf)
            
        else:
            self.step.genInfo(" HERE IS ELSE")
            
            a1 = self.out1.split('\n')
            self.step.genInfo(a1)
            self.step.genInfo(" ====== above a1 ======= ")
            a2 = []
            for x in a1:
                x1 = x.replace('\r','')
                a2.append(x1)
            self.step.genInfo(" ====== a2 ===== ")
            self.step.genInfo(a2)
        
            for x in a2:
                self.step.genInfo(x)
                self.step.genInfo("============================= ")
                if x == "Transceiver detail for %s" % interf:
                    self.step.genInfo(" HERE HERE ")
                    tidx1 = a2.index(x)
                    self.step.genInfo("tidx1 = %s " % tidx1)
              
                if x == "Status:":
                    tidx2 = a2.index(x)
                    self.step.genInfo("tidx2 = %s " % tidx2)
                if x == "Alarms:":
                    tidx3 = a2.index(x)  
                    self.step.genInfo(tidx3)                
                    break
            a3 = a2[tidx1:tidx2]
            self.step.genInfo (" ============== a3 ==================== ")
            self.step.genInfo(a3)
        
            trand = {}
            for x in a3:
                m1 = re.search('^\s+(Type)\s+:\s(.*)', x)
                if m1 != None:
                    k1 = m1.group(1)
                    v1 = m1.group(2)
                    self.step.genInfo("k1 = %s" % k1)
                    self.step.genInfo("v1 = %s" % v1)
                
                
                
                m2 = re.search('(Part Number)\s+:\s(.*)', x)
                if m2 != None:
                    k2 = m2.group(1)
                    v2 = m2.group(2)
                    self.step.genInfo("k2 = %s" % k2)
                    self.step.genInfo("v2 = %s" % v2)
                
                m3 = re.search('(Revision)\s+:\s(.*)', x)
                if m3 != None:
                    k3 = m3.group(1)
                    v3 = m3.group(2)
                    self.step.genInfo("k3 = %s" % k3)
                    self.step.genInfo("v3 = %s" % v3)
                
                m4 = re.search('(Serial Number)\s+:\s(.*)', x)
                if m4 != None:
                    k4 = m4.group(1)
                    v4 = m4.group(2)
                    self.step.genInfo("k4 = %s" % k4)
                    self.step.genInfo("v4 = %s" % v4)
                
                
                m5 = re.search('(Serial Number)\s+:\s(.*)', x)
                if m5 != None:
                    k5 = m5.group(1)
                    v5 = m5.group(2)
                    self.step.genInfo("k5 = %s" % k5)
                    self.step.genInfo("v5 = %s" % v5)
                
                m6 = re.search('(Vendor)\s+:\s(.*)', x)
                if m6 != None:
                    k6 = m6.group(1)
                    v6 = m6.group(2)
                    self.step.genInfo("k6 = %s" % k6)
                    self.step.genInfo("v6 = %s" % v6)
                
                m7 = re.search('(Supported)\s+:\s(.*)', x)
                if m7 != None:
                    k7 = m7.group(1)
                    v7 = m7.group(2)
                    self.step.genInfo("k7 = %s" % k7)
                    self.step.genInfo("v7 = %s" % v7)
                else:
                    k7="Supported"
                    v7=""
                
                m8 = re.search('(Form Factor)\s+:\s(.*)', x)
                if m8 != None:
                    k8 = m8.group(1)
                    v8 = m8.group(2)
                    self.step.genInfo("k8 = %s" % k8)
                    self.step.genInfo("v8 = %s" % v8)
                
                m9 = re.search('(Cable Type)\s+:\s(.*)', x)
                if m9 != None:
                    k9 = m9.group(1)
                    v9 = m9.group(2)
                    self.step.genInfo("k9 = %s" % k9)
                    self.step.genInfo("v9 = %s" % v9)
                
                m10 = re.search('(Speed)\s+:\s(.*)', x)
                if m10 != None:
                    k10 = m10.group(1)
                    v10 = m10.group(2)
                    self.step.genInfo("k10 = %s" % k10)
                    self.step.genInfo("v10 = %s" % v10)
                
                m11 = re.search('(Length)\s+:\s(.*)', x)
                if m11 != None:
                    k11 = m11.group(1)
                    v11 = m11.group(2)
                    self.step.genInfo("k11 = %s" % k11)
                    self.step.genInfo("v11 = %s" % v11)
                
                m12 = re.search('(Diagnostics)\s+:\s(.*)', x)
                if m12 != None:
                    k12 = m12.group(1)
                    v12 = m12.group(2)
                    self.step.genInfo("k12 = %s" % k12)
                    self.step.genInfo("v12 = %s" % v12)
                
                
                m13 = re.search('(Removable)\s+:\s(.*)', x)
                if m13 != None:
                    k13 = m13.group(1)
                    v13 = m13.group(2)
                    self.step.genInfo("k13 = %s" % k13)
                    self.step.genInfo("v13 = %s" % v13)
                
                m14 = re.search('(Connector Type)\s+:\s(.*)', x)
                if m14 != None:
                    k14 = m14.group(1)
                    v14 = m14.group(2)
                    self.step.genInfo("k14 = %s" % k14)
                    self.step.genInfo("v14 = %s" % v14)
                
                    break
            trand["%s" % k1]="%s" % v1
            trand["%s" % k2]="%s" % v2
            trand["%s" % k3]="%s" % v3
            trand["%s" % k4]="%s" % v4
            trand["%s" % k5]="%s" % v5
            trand["%s" % k6]="%s" % v6
            trand["%s" % k7]="%s" % v7
            trand["%s" % k8]="%s" % v8
            trand["%s" % k9]="%s" % v9
            trand["%s" % k10]="%s" % v10
            trand["%s" % k11]="%s" % v11
            trand["%s" % k12]="%s" % v12
            trand["%s" % k13]="%s" % v13
            trand["%s" % k14]="%s" % v14
            self.step.genInfo(json.dumps(trand, indent=4))  
            return trand        
            
 
    def tranceiver_interface_detail_Status(self, interf):
        self.out1 = self.spsessions[0].execute("show transceiver %s detail" % interf)
        a1 = self.out1.split('\n')
        self.step.genInfo(a1)
        self.step.genInfo(" ====== above a1 ======= ")
        a2 = []
        for x in a1:
            x1 = x.replace('\r','')
            a2.append(x1)
        self.step.genInfo(" ====== a2 ===== ")
        self.step.genInfo(a2)
        
        for x in a2:
            self.step.genInfo(x)
            self.step.genInfo("============================= ")
            if x == "Transceiver detail for twan0":
                self.step.genInfo(" HERE HERE ")
                tidx1 = a2.index(x)
                self.step.genInfo("tidx1 = %s " % tidx1)
              
            if x == "Status:":
                tidx2 = a2.index(x)
                self.step.genInfo("tidx2 = %s " % tidx2)
            if x == "Alarms:":
                tidx3 = a2.index(x)  
                self.step.genInfo(tidx3)                
                break
        a3 = a2[tidx2:tidx3]
        self.step.genInfo (" ============== a3 ==================== ")
        self.step.genInfo(a3)
        
        trand = {} 
        for x in a3:
            m1 = re.search('^\s+(Temperature)\s+:\s(.*)', x)
            if m1 != None:
                k1 = m1.group(1)
                v1 = m1.group(2)
                self.step.genInfo("k1 = %s" % k1)
                self.step.genInfo("v1 = %s" % v1)
            m2 = re.search('(Voltage)\s+:\s(.*)', x)  
            if m2 != None:
                k2 = m2.group(1)
                v2 = m2.group(2)
                self.step.genInfo("k2 = %s" % k2)
                self.step.genInfo("v2 = %s" % v2)            
            m3 = re.search('(Tx Bias)\s+:\s(.*)', x)
            if m3 != None:
                k3 = m3.group(1)
                v3 = m3.group(2)
                self.step.genInfo("k3 = %s" % k3)
                self.step.genInfo("v3 = %s" % v3)
            m4 = re.search('(Tx Power)\s+:\s(.*)', x)
            if m4 != None:
                k4 = m4.group(1)
                v4 = m4.group(2)
                self.step.genInfo("k4 = %s" % k4)
                self.step.genInfo("v4 = %s" % v4)
            m5 = re.search('(Rx Power)\s+:\s(.*)', x)
            if m5 != None:
                k5 = m5.group(1)
                v5 = m5.group(2) 
                self.step.genInfo("k5 = %s" % k5)
                self.step.genInfo("v5 = %s" % v5)
        trand["%s" % k1]="%s" % v1
        trand["%s" % k2]="%s" % v2
        trand["%s" % k3]="%s" % v3
        trand["%s" % k4]="%s" % v4
        trand["%s" % k5]="%s" % v5 
        self.step.genInfo(json.dumps(trand, indent=4))  
        return trand         
 
 
    def tranceiver_interface_detail_Alarm(self, interf):
        self.out1 = self.spsessions[0].execute("show transceiver %s detail" % interf)
        a1 = self.out1.split('\n')
        self.step.genInfo(a1)
        self.step.genInfo(" ====== above a1 ======= ") 
        a2 = []
        for x in a1:
            x1 = x.replace('\r','')
            a2.append(x1)
        self.step.genInfo(" ====== a2 ===== ")
        self.step.genInfo(a2)
        
        for x in a2:
            self.step.genInfo(x)
            self.step.genInfo("============================= ")
            if x == "Transceiver detail for twan0":
                self.step.genInfo(" HERE HERE ")
                tidx1 = a2.index(x)
                self.step.genInfo("tidx1 = %s " % tidx1)
              
            if x == "Status:":
                tidx2 = a2.index(x)
                self.step.genInfo("tidx2 = %s " % tidx2)
            if x == "Alarms:":
                tidx3 = a2.index(x)  
                self.step.genInfo(tidx3)                
                break
        a3 = a2[tidx3::]
        self.step.genInfo (" ============== a3 ==================== ")
        self.step.genInfo(a3) 
        self.alarm = a3[2]
        return self.alarm
 

    def getAll_InterfaceName(self):
        out1 = applianceGetBySp(RestURL.DEPLOYMENT, self.sps[0])
        #self.step.genInfo(json.dumps(out1, indent=4))
        for key in list(out1.keys()):
            if key == "modeIfs":
                self.intf1 = out1[key]
             
        self.intf2 = []             
        for x in self.intf1:
            for key in list(x.keys()):
                if key == "ifName":
                    self.intf2.append(x[key])
                    
        #self.step.genInfo(json.dumps(self.intf2, indent=4))   
        
        return self.intf2



    def getInterfaceIndex(self, intout, interf):        
        #intout = applianceGetBySp(RestURL.NETWORK_INTERFACES, self.sps[0])
        #self.step.genInfo(json.dumps(intout, indent=4))
        for key in list(intout.keys()):
            if key == "ifInfo":
                out1 = intout[key]
        for x in out1:
            for key in list(x.keys()):
                if key == "ifname":
                    if x[key] == interf:
                        idx = out1.index(x)  
        self.step.genInfo(" %s index number = %s " % (interf, idx))
        return idx


    def getApplianceInterfaceUI(self, interf):
        intout = applianceGetBySp(RestURL.NETWORK_INTERFACES, self.sps[0])
        self.step.genInfo(json.dumps(intout, indent=4))
        for key in list(intout.keys()):
            if key == "ifInfo":
                out1 = intout[key]
        #self.step.genInfo(" ============================================= ")
        #self.step.genInfo(json.dumps(out1, indent=4))
        for x in out1:
            for key in list(x.keys()):
                if key == "ifname":
                    if x[key] == interf:
                        out2 = x
        self.step.genInfo(" ============================================= ")
        self.step.genInfo(json.dumps(out2, indent=4))
        return out2


    def get3part(self, ipa):
        self.m1 = re.search(r'\d+\.\d+\.\d+', ipa)
        if self.m1 != None:
            return self.m1.group()
        else:
            self.step.genInfo(" No first 3 parts of ip address return. ")


    def find_route(self, spnum, route):
        self.flag1 = 0      
        for x1 in range(12):
            if self.flag1 == 0:
                time.sleep(5)
                self.out1 = self.spsessions[0].execute("show subnet")
                self.step.genInfo(self.out1)
                self.out2 = self.out1.split('\n')
                self.step.genInfo(self.out2)
                self.out3 = []            
                for aa in self.out2:
                    aa1 = aa.replace("\r","")
                    self.out3.append(aa1)
                    self.m1 = re.search('%s' % route, aa)
                    if self.m1 != None:
                        self.step.genInfo(" Found the ip, loop number= %s" % x1)
                        self.flag1 = 1
                        break
                    else:
                        self.step.genInfo("Still not found %s in %s, loop = %s" % (route, self.sp_names[spnum], x1)) 
               
        return self.flag1
    
            

    def show_system_disk(self, spnum):
        self.disk1 = []
        self.out1 = self.spsessions[0].execute('show system disk')
        self.step.genInfo(self.out1)
        self.out2 = self.out1.split('\n')
        
        #self.step.genInfo(" ================================= ")
        #self.step.genInfo(json.dumps(self.out2, indent=4))
        #self.step.genInfo(" ================================= ")
        self.out3 = []
        for x in self.out2:
            self.step.genInfo(x)
            a1 = x.replace('\r', '')
            self.out3.append(a1)
        #self.step.genInfo(" ================================= ")
        #self.step.genInfo(json.dumps(self.out3, indent=4))
        #self.step.genInfo(" ================================= ")    
        
        for y in range(10):
            for x in range(len(self.out3)):
                if self.out3[x] == "Disk ID %s" % y:
                    self.index = self.out3.index("Disk ID %s" % y)
                    self.step.genInfo(self.index)
                    self.m1 = re.search('\s+Pairing Disk ID:\s+(\d+|n/a)', self.out3[(self.index+1)])
                    if self.m1 != None:
                        self.b1 = self.m1.group(1)
                        #self.step.genInfo("y = %s, self.m1.group(1) = %s" % (y, self.m1.group(1)))
                        #self.disk1.append({'Disk_ID_%s' % y: y, 'Pairing_Disk_ID': self.m1.group(1)})
                    self.m2 = re.search('\s+Status:\s+(OK|---)', self.out3[(self.index+2)])
                    if self.m2 != None:
                        self.b2 = self.m2.group(1)
                    self.m3 = re.search('\s+% Complete:\s+(\d+)', self.out3[(self.index+3)])
                    if self.m3 != None:
                        self.b3 = self.m3.group(1)
                    self.m4 = re.search('\s+Size:\s+(\d+\s+\w+)', self.out3[(self.index+4)])
                    if self.m4 != None:
                        self.b4 = self.m4.group(1)
                    self.m5 = re.search('\s+Serial Number:\s+(\d+|---)', self.out3[(self.index+5)])     
                    if self.m5 != None:
                        self.b5 = self.m5.group(1)
                    self.m6 = re.search('\s+Removable:\s+(\w+)', self.out3[(self.index+6)])                        
                    if self.m6 != None:
                        self.b6 = self.m6.group(1)
                        self.disk1.append({'Disk_ID_%s' % y: y, 'Pairing_Disk_ID': self.b1, 'Status': self.b2, '%_Complete': self.b3, 'Size': self.b4, 'Serial_number': self.b5, 'Removable': self.b6})
                                              
        self.step.genInfo(json.dumps(self.disk1, indent=4))
        return self.disk1

                

    def resetFactory_rebootSP(self, sphandle):
        self.step.genStep(" FACTORY REBOOT .")
        self.spsessions[0].flush()
        self.spsessions[0] = sphandle
        self.spsessions[0].execute('write memory')
        self.spsessions[0].execute('config t')  
        self.spsessions[0].execute('write memory')  
        is_fail = False
        try:
            ret=self.spsessions[0].execute('reset factory')
            time.sleep(2)
            self.spsessions[0].execute('reboot')
        except(Exception) as e:
            self.step.genInfo(str(e))
            is_fail = True
            self.step.genInfo(" Reboot, lost connection.")
            self.spsessions[0].close         
        
        #self.spsessions[0].execute('reset factory')
        #time.sleep(2)
        #self.spsessions[0].execute('reboot')
        self.step.genInfo(" FACTORY REBOOT ....Waiting SP1 rebooting, wait 600 seconds .... ")
        time.sleep(540)
        self.spsessions[0].close()
        self.spsession_shell.close()
        self.spsession_shell1.close()
        self.spsessions[0] = ApplianceSession(self.sps[0])
        out2 = self.spsessions[0].execute('show version')
        self.step.genInfo(out2)
        self.settingLog_CLI()
        self.spsessions[0].execute('write memory')
        return self.spsessions[0]



    def emptydb_rebootSP(self, sphandle):
        self.spsessions[0].flush()
        self.spsessions[0] = sphandle
        self.spsessions[0].execute('write memory')
        self.spsessions[0].execute('config t')
        self.spsessions[0].execute('write memory')
        is_fail = False
        try:
            ret=self.spsessions[0].execute('reboot empty-db')
        except(Exception) as e:
            self.step.genInfo(str(e))
            is_fail = True
            self.step.genInfo(" Reboot, lost connection.")
            self.spsessions[0].close        
         
        #self.spsessions[0].execute('reboot empty-db')
        time.sleep(2)
        #self.spsessions[0].execute('reboot')
        self.step.genInfo(" Waiting SP1 rebooting, wait 600 seconds .... ")
        time.sleep(600)
        self.spsessions[0].close()
        self.spsession_shell.close()
        self.spsession_shell1.close()
        self.spsessions[0] = ApplianceSession(self.sps[0])
        out2 = self.spsessions[0].execute('show version')
        self.step.genInfo(out2)
        self.settingLog_CLI()
        self.spsessions[0].execute('write memory')
        return self.spsessions[0]



    def rebootSP(self, sphandle):
        try:
            self.spsessions[0].flush()
            self.spsessions[0] = sphandle
            self.spsessions[0].execute('config t')
            time.sleep(5)
            self.spsessions[0].execute('write mem')
            time.sleep(10)
            self.spsessions[0].execute('reboot')
            time.sleep(10)
            #self.spsessions[0].execute('reboot')
            self.spsessions[0].close()
        #except(urllib2.HTTPError, urllib2.URLError, ValueError, EOFError), e:
        except Exception as e:
            is_fail = True
            self.step.genInfo(str(e))
            self.step.genInfo(" It is ok. ")
            #time.sleep(240)

        self.spsessions[0].close
        self.spsession_shell.close()
        self.spsession_shell1.close()
 
        self.step.genInfo(" Waiting SP1 rebooting, wait 360 seconds .... ")
        time.sleep(360)
        try:
            for loopA in range(30):
                self.step.genInfo(" Wait another 30 second, loopA = %s" % loopA)
                time.sleep(30) 
                self.spsessions[0] = ApplianceSession(self.sps[0])
                out2 = self.spsessions[0].execute('show version')
                self.step.genInfo(out2)
                self.m1 = re.search('Release:',out2)
                if self.m1 != None:
                    break
                else:
                    pass                
        except Exception as e:
            is_fail = True
            self.step.genInfo(str(e))
            self.step.genInfo(" It is ok. ")
        self.settingLog_CLI()
        self.spsessions[0].execute('write memory')    
        return self.spsessions[0]


    def rebootSP1(self, sphandle):
        try:
            self.spsessions[0].flush()
            self.spsessions[0] = sphandle
            self.spsessions[0].execute('config t')
            self.spsessions[0].execute('write mem')
            time.sleep(10)
            self.spsessions[0].execute('reboot')
            #self.spsessions[0].execute('reboot')
            self.spsessions[0].close()
        #except(urllib2.HTTPError, urllib2.URLError, ValueError, EOFError), e:
        except Exception as e:
            is_fail = True
            self.step.genInfo(str(e))
            self.step.genInfo(" It is ok. ")
            #time.sleep(240)

        self.spsessions[0].close
        self.spsession_shell.close()
        self.spsession_shell1.close()
 
        self.step.genInfo(" Waiting SP1 rebooting, wait 420 seconds .... ")
        time.sleep(420)
        
        self.spsessions[0] = ApplianceSession(self.sps[0])
        out2 = self.spsessions[0].execute('show version')
        self.step.genInfo(out2)
        self.settingLog_CLI()
        self.spsessions[0].execute('write memory')
        return self.spsessions[0]


    def ping_output(self, spnum, ipa):
        pass
        '''        
        #applianceCliToShell(self.spsessions[spnum])
        #self.spsessions[spnum].execute("rm -f temp1")
        #time.sleep(3)
        #self.spsessions[spnum].execute("ping -c 30 %s > temp1" % ipa)
        #time.sleep(30)
        #self.out1 = self.spsessions[spnum].execute("cat temp1 | grep '20 received'")        
        #self.step.genInfo(self.out1)
        #self.step.genInfo(len(self.out1))
        #self.length = len(self.out1)
        #applianceShellToCli(self.spsessions[spnum])
        #return self.length
        '''
        
    def show_transceiver_cli(self, spnum, intfname):
        pass
        #self.dic = {}
        #applianceCliToShell(self.spsessions[spnum])
        
        #self.out1 = self.spsessions[0].execute("sc show transceiver | grep %s " % intfname)
        #self.out1 = self.spsessions[0].execute("cat temp1 | awk '{print %0}'")
        #self.step.genInfo(" ======================= ")
        #self.step.genInfo(self.out1)
        #self.len1 = len(self.out1)
        #self.step.genInfo(self.len1)
        #self.step.genInfo(" ======================= ")        
        
        #self.out2 = self.out1.split(' ')
        #self.step.genInfo(json.dumps(self.out2, indent=4))
        #for x in self.out2:
        #    self.step.genInfo(x)
        
        #self.temp1 = []
        #for x in self.out2:
        #    if len(x) != 0:
        #        self.temp1.append(x)
        #self.step.genInfo("self.temp1 = %s" % self.temp1)
        #self.dic["type"] = self.temp1[1]
        #self.dic["part_number"] = self.temp1[2]
        #self.dic["revision"] = self.temp1[3]
        #self.dic["serial_number"] = self.temp1[4]
        #self.dic["speed"] = self.temp1[5]
        #self.dic["length_1"] = self.temp1[6]
        #self.dic["length_2"] = self.temp1[7]
        #self.dic["supported"] = self.temp1[8]
        #self.step.genInfo(json.dumps(self.dic, indent=4))
                        
        #self.step.genInfo(json.dumps(self.dic, indent=4))
        #applianceShellToCli(self.spsessions[spnum])
        #return self.dic
        
        
        
    def get_ne_id(self, appname):
        self.a1 = getGmsRestSession(GmsRestURL.APPLIANCE)  
        self.step.genInfo(json.dumps(self.a1, indent=4))
        for x in self.a1:
            for key in list(x.keys()):
                if key == 'hostName':
                    if x[key] == appname:
                        self.index = self.a1.index(x)
        #self.step.genInfo(self.index)
        for key in list(self.a1[self.index].keys()):
            if key == 'nePk':
                self.app_neid = self.a1[self.index][key]
        return self.app_neid


    def get_appliance_gms_interface(self, appname, intf):
        self.c1 = self.c2 = 0
        self.a1 = getGmsRestSession(GmsRestURL.INTERFACESTATE_NEPK % self.app_neid)
        #self.step.genInfo(json.dumps(self.a1, indent=4))
        self.appliance_mode = self.a1['sysConfig']
        #self.step.genInfo(" ======================================= ")
        #self.step.genInfo(json.dumps(self.appliance_mode, indent=4))
        if self.a1['sysConfig']['submode'] == 'inline':
            self.c1 = 1
        else:
            self.c1 = 0
        if self.a1['sysConfig']['mode'] == 'router':
            self.c2 = 1
        else:
            self.c2 = 0
        if self.c1 == 1 and self.c2 == 1:
            self.step.genInfo(" %s is inline router mode " % self.sp_names[0])
        else:
            raise AssertionError(" %s is not inline router mode " % self.sp_names[0])
            
       
        self.intall = self.a1['ifInfo']
        #self.step.genInfo(" ======================================= ")
        #self.step.genInfo(json.dumps(self.intall, indent=4))
        #self.step.genInfo(" ======================================= ")
        for x in range(len(self.intall)):
            if self.intall[x]['ifname'] == intf:
                self.tlan1 = self.intall[x]
                       
        self.step.genInfo(json.dumps(self.tlan1, indent=4))
        return self.tlan1            



    def show_interface_admin_link_only(self, spnum, intf):    
        self.spsessions[0].flush()
        self.cliout = []
        time.sleep(10)
        self.a1 = self.spsessions[0].execute("show interface %s" % intf)  
        self.step.genInfo(self.a1) 
        self.step.genInfo(" ************************** " )        
        self.out7 = self.a1.split("\n")
        self.step.genInfo(self.out7) 
        for aa in self.out7:        
            self.m6 = re.search('Admin up:\s+(.*)', aa) 
            if self.m6 != None:
                s1 = self.m6.group()
                s2 = self.m6.group(1)
                s3 = s2.split("\r")
                self.step.genInfo(s3)
                s4 = s2.replace("\r","")
                self.step.genInfo(s4)
                self.downAdmin = s4
                self.cliout.append(s4)
        
        

        self.a2 = self.spsessions[0].execute("show interface %s" % intf)  
        self.step.genInfo(self.a2) 
        self.step.genInfo(" ************************** " )        
        self.out7 = self.a2.split("\n")
        self.step.genInfo(self.out7) 
        for aa in self.out7:        
            self.m6 = re.search('Link up:\s+(.*)', aa) 
            if self.m6 != None:
                s1 = self.m6.group()
                s2 = self.m6.group(1)
                s3 = s2.split("\r")
                self.step.genInfo(s3)
                s4 = s2.replace("\r","")
                self.step.genInfo(s4)
                self.downLink = s4
                self.cliout.append(s4)
                      
        return self.downAdmin, self.downLink




    def show_interface_Unknown(self, spnum, intf):
        time.sleep(10)
        self.c2 = 0
        self.c3 = 0
        self.cliout = []
        
        self.out2 = self.spsessions[0].execute("show interface %s" % intf)          
        self.m1 = re.search('HW address:\s+(.*)', self.out2)
        if self.m1 != None:
            self.mac = self.m1.group(1)
            self.cliout.append(self.mac)
            self.c2 = 1
        else:
            self.c2 = 0        
        
        self.out3 = self.spsessions[0].execute("show interface %s" % intf)
        self.m2 = re.search('IPv4 address:\s+(.*)', self.out3)
        self.out30 = self.spsessions[0].execute("show interface %s" % intf)
        self.m20 = re.search('IP address:\s+(.*)', self.out30)
        if self.m2 != None and self.m20 == None:
            self.step.genInfo(" self.m2 != None and self.m20 == None ")
            self.ipa = self.m2.group(1)
            self.cliout.append(self.ipa)
            self.c3 = 1
                    
        elif self.m2 == None and self.m20 != None:
            self.step.genInfo(" self.m2 == None and self.m20 != None ")
            self.ipa = self.m20.group(1)
            self.cliout.append(self.ipa)
            self.c3 = 1
        else:
            self.step.genInfo(" NOT IP address, NOT IPv4 address")
            self.c3 = 0                    
        
        self.out4 = self.spsessions[0].execute("show interface %s" % intf)    
        self.m3 = re.search('Speed:\s+(.*)', self.out4)
        if self.m3 != None:
            self.speed = self.m3.group(1)
            self.cliout.append(self.speed)
 
 
        self.out5 = self.spsessions[0].execute("show interface %s" % intf)    
        self.m4 = re.search('Duplex:\s+(.*)', self.out5)
        if self.m4 != None:
            self.duplex = self.m4.group(1)
            self.cliout.append(self.duplex)

        self.out6 = self.spsessions[0].execute("show interface %s" % intf)    
        self.m5 = re.search('MTU:\s+(.*)', self.out6)
        if self.m5 != None:
            self.mtu = self.m5.group(1)
            self.cliout.append(self.mtu)
        
        self.step.genInfo(" ******* ")
        self.step.genInfo(self.cliout)
        self.step.genInfo(self.c2)
        self.step.genInfo(self.c3)
        self.step.genInfo(" ******* ")
        
        if self.c2 == 1 and self.c3 == 1:
            self.step.genInfo(" %s has mac, ip address, speed , duplex, mtu return " % intf)
            return self.cliout
        else:
            raise AssertionError(" Missing mac or ip address or speed or duplex or mtu. ")


    def show_interface_admin_link(self, intf):
        
        self.clioutA = []
        
        self.spsessions[0].flush()
        self.cliout = []
        time.sleep(10)
        self.a1 = self.spsessions[0].execute("show interface %s" % intf)  
        self.step.genInfo(self.a1) 
        self.step.genInfo(" ************************** " )        
        self.out7 = self.a1.split("\n")
        self.step.genInfo(self.out7) 
        for aa in self.out7:        
            self.m6 = re.search('Admin up:\s+(.*)', aa) 
            if self.m6 != None:
                s1 = self.m6.group()
                s2 = self.m6.group(1)
                s3 = s2.split("\r")
                self.step.genInfo(s3)
                s4 = s2.replace("\r","")
                self.step.genInfo(s4)
                self.downAdmin = s4
                self.clioutA.append(s4)
        
        

        self.a2 = self.spsessions[0].execute("show interface %s" % intf)  
        self.step.genInfo(self.a2) 
        self.step.genInfo(" ************************** " )        
        self.out7 = self.a2.split("\n")
        self.step.genInfo(self.out7) 
        for aa in self.out7:        
            self.m6 = re.search('Link up:\s+(.*)', aa) 
            if self.m6 != None:
                s1 = self.m6.group()
                s2 = self.m6.group(1)
                s3 = s2.split("\r")
                self.step.genInfo(s3)
                s4 = s2.replace("\r","")
                self.step.genInfo(s4)
                self.downLink = s4
                self.clioutA.append(s4)
                      
            
        return self.clioutA




    def show_interface(self, spnum, intf):
        time.sleep(10)
        for z1 in range(30):
            self.out4 = self.spsessions[0].execute("show interface %s" % intf)    
            self.m3 = re.search('Speed:\s+(.*)', self.out4)
            if self.m3 != None:
                self.speed = self.m3.group(1)
                if self.m3.group(1) == "UNKNOWN":
                    time.sleep(15)
                else:
                    break                
               
        self.c1 = 0
        self.c2 = 0
        self.c3 = 0
        self.cliout = []
        #applianceCliToShell(self.spsessions[spnum])
        self.flag1 = 0
        for a in range(10):
            self.out1 = self.spsessions[0].execute("show interface %s" % intf)
            self.step.genInfo(" ======================= ")
            self.step.genInfo(self.out1)
            self.len1 = len(self.out1)
            self.step.genInfo(self.len1)
            self.step.genInfo(" ======================= ")
           
            self.m0 = re.search('Unknown interface', self.out1)
            if self.m0 != None:
                self.step.genInfo(" %s interface %s does not exist. " % (self.sp_names[0], intf))
                raise AssertionError(" interface does not exist.")
            else:
                self.step.genInfo(" exist interface")            
            if len(self.out1) > 25:
                self.c1 = 1
                self.flag1 = 1
                break
            else:
                time.sleep(5)
                
        if self.flag1 == 0 or len(self.out1) <= 25:
            raise AssertionError(" show interface %s, cli output has nothing return. " % intf)
        
        for a in range(10):
            self.out2 = self.spsessions[0].execute("show interface %s" % intf)          
            self.m1 = re.search('HW address:\s+(.*)', self.out2)
            if self.m1 != None:
                self.mac = self.m1.group(1)
                self.mac2 = self.mac.replace("\r","")
                self.cliout.append(self.mac2)
                self.c2 = 1
                break
            else:
                self.c2 = 0
                time.sleep(5)
        
        for a in range(10):        
            self.out3 = self.spsessions[0].execute("show interface %s" % intf)
            self.m2 = re.search('IPv4 address:\s+(.*)', self.out3)
        
            self.out30 = self.spsessions[0].execute("show interface %s" % intf)
            self.m20 = re.search('IP address:\s+(.*)', self.out30)
            if self.m2 != None and self.m20 == None:
                self.ipa = self.m2.group(1)
                self.ipa2 = self.ipa.replace("\r","")
                self.cliout.append(self.ipa2)
                self.c3 = 1
                self.step.genInfo("match IPv4 = %s" % self.m2.group(1))
                break
            elif self.m2 == None and self.m20 != None:
                self.ipa = self.m20.group(1)
                self.ipa2 = self.ipa.replace("\r","")
                self.cliout.append(self.ipa2)
                self.c3 = 1
                self.step.genInfo("match IP = %s" % self.m20.group(1))
                break
            else:
                self.c3 = 0
                time.sleep(5)    
                
                     
        for a in range(10):        
            self.out4 = self.spsessions[0].execute("show interface %s" % intf)    
            self.m3 = re.search('Speed:\s+(.*)', self.out4)
            if self.m3 != None:
                self.speed = self.m3.group(1)
                self.speed2 = self.speed.replace("\r","")
                self.cliout.append(self.speed2)
                break
            else:
                time.sleep(5)
 
        for a in range(10):
            self.out5 = self.spsessions[0].execute("show interface %s" % intf)    
            self.m4 = re.search('Duplex:\s+(.*)', self.out5)
            if self.m4 != None:
                self.duplex = self.m4.group(1)
                self.duplex2 = self.duplex.replace("\r","")
                self.cliout.append(self.duplex2)
                break
            else:
                time.sleep(5)

        for a in range(10):
            self.out6 = self.spsessions[0].execute("show interface %s" % intf)    
            self.m5 = re.search('MTU:\s+(.*)', self.out6)
            if self.m5 != None:
                self.mtu = self.m5.group(1)
                self.mtu2 = self.mtu.replace("\r","")
                self.cliout.append(self.mtu2)
                break
            else:
                time.sleep(5)
      
        #applianceShellToCli(self.spsessions[spnum])
        self.step.genInfo("cliout = %s" % self.cliout)
        if self.c1 == 1 and self.c2 == 1 and self.c3 == 1:
            self.step.genInfo(" %s has mac, ip address, speed , duplex, mtu return " % intf)
            return self.cliout
        else:
            raise AssertionError(" Missing mac or ip address or speed or duplex or mtu. ")


    def show_interface_2(self, spnum, intf):
        self.spsessions[0].flush()
        time.sleep(10)

        self.c1 = 0
        self.c2 = 0
        self.c3 = 0
        self.cliout = []
        #applianceCliToShell(self.spsessions[spnum])
        self.out1 = self.spsessions[0].execute("show interface %s" % intf)
        self.step.genInfo(" ======================= ")
        self.step.genInfo(self.out1)
        self.len1 = len(self.out1)
        self.step.genInfo(self.len1)
        self.step.genInfo(" ======================= ")
        
        self.out2 = self.spsessions[0].execute("show interface %s" % intf)          
        self.m1 = re.search('HW address:\s+(.*)', self.out2)
        self.step.genInfo(self.out2)
        if self.m1 != None:
            self.mac = self.m1.group(1)
            self.mac2 = self.mac.replace("\r","")
            self.cliout.append(self.mac2)
            self.c2 = 1
        else:
            self.c2 = 0
        self.step.genInfo(self.cliout)        
        

        self.out3 = self.spsessions[0].execute("show interface %s" % intf)
        self.m2 = re.search('IPv4 address:\s+(.*)', self.out3)
        self.out30 = self.spsessions[0].execute("show interface %s" % intf)
        self.m20 = re.search('IP address:\s+(.*)', self.out30)
        if self.m2 != None:
            self.step.genInfo(" m2 true ")
            self.ipa = self.m2.group(1)
            self.ipa2 = self.ipa.replace("\r","")
            self.cliout.append(self.ipa2)
            self.c3 = 1
        
        elif self.m20 != None:
            self.step.genInfo(" m20 true ")
            self.ipa = self.m20.group(1)
            self.ipa2 = self.ipa.replace("\r","")
            self.cliout.append(self.ipa2)
            self.c3 = 1
        else:
            self.step.genInfo(" nothing true ")
            self.c3 = 0        

        self.step.genInfo(self.cliout)

        
        self.out4 = self.spsessions[0].execute("show interface %s" % intf)    
        self.m3 = re.search('Speed:\s+(.*)', self.out4)
        if self.m3 != None:
            self.speed = self.m3.group(1)
            self.speed2 = self.speed.replace("\r","")
            self.cliout.append(self.speed2)
 
 
        self.out5 = self.spsessions[0].execute("show interface %s" % intf)    
        self.m4 = re.search('Duplex:\s+(.*)', self.out5)
        if self.m4 != None:
            self.duplex = self.m4.group(1)
            self.duplex2 = self.duplex.replace("\r","")
            self.cliout.append(self.duplex2)

        self.out6 = self.spsessions[0].execute("show interface %s" % intf)    
        self.m5 = re.search('MTU:\s+(.*)', self.out6)
        if self.m5 != None:
            self.mtu = self.m5.group(1)
            self.mtu2 = self.mtu.replace("\r","")
            self.cliout.append(self.mtu2)
        
        self.out7 = self.spsessions[0].execute("show interface %s" % intf)    
        self.m6 = re.search('Admin up:\s+(.*)', self.out7)
        if self.m6 != None:
            self.admin = self.m6.group(1)
            self.admin2 = self.admin.replace("\r","")
            self.cliout.append(self.admin2)        
        
        self.out8 = self.spsessions[0].execute("show interface %s" % intf)    
        self.m7 = re.search('Link up:\s+(.*)', self.out8)
        if self.m7 != None:
            self.link = self.m7.group(1)
            self.link2 = self.link.replace("\r","")
            self.cliout.append(self.link2)                
        
        #applianceShellToCli(self.spsessions[spnum])
        self.step.genInfo(" cliout = %s" % self.cliout)
        return self.cliout        



        

    def show_interface_1(self, spnum, intf):
        self.spsessions[0].flush()
        time.sleep(10)
        
        self.c1 = 0
        self.c2 = 0
        self.c3 = 0
        self.cliout = []
        #applianceCliToShell(self.spsessions[spnum])
        self.out1 = self.spsessions[0].execute("show interface %s" % intf)
        self.step.genInfo(" ======================= ")
        self.step.genInfo(self.out1)
        self.len1 = len(self.out1)
        self.step.genInfo(self.len1)
        self.step.genInfo(" ======================= ")
        
        self.out2 = self.spsessions[0].execute("show interface %s" % intf)          
        self.m1 = re.search('HW address:\s+(.*)', self.out2)
        self.step.genInfo(self.out2)
        if self.m1 != None:
            self.mac = self.m1.group(1)
            self.mac2 = self.mac.replace("\r","")
            self.cliout.append(self.mac2)
            self.c2 = 1
        else:
            self.c2 = 0
        self.step.genInfo(self.cliout)        
        
        
        self.out3 = self.spsessions[0].execute("show interface %s" % intf)
        self.m2 = re.search('IPv4 address:\s+(.*)', self.out3)
        self.step.genInfo(self.m2) 
        self.out30 = self.spsessions[0].execute("show interface %s" % intf)
        self.m20 = re.search('IP address:\s+(.*)', self.out30)
        if self.m2 != None:
            self.step.genInfo(" m2 true ")
            self.ipa = self.m2.group(1)
            self.ipa2 = self.ipa.replace("\r","")
            self.cliout.append(self.ipa2)
            self.c3 = 1
        
        elif self.m20 != None:
            self.step.genInfo(" m20 true ")
            self.ipa = self.m20.group(1)
            self.ipa2 = self.ipa.replace("\r","")
            self.cliout.append(self.ipa2)
            self.c3 = 1
        else:
            self.step.genInfo(" nothing true ")
            self.c3 = 0        

        self.step.genInfo(self.cliout)

        
        self.out4 = self.spsessions[0].execute("show interface %s" % intf)    
        self.m3 = re.search('Speed:\s+(.*)', self.out4)
        if self.m3 != None:
            self.speed = self.m3.group(1)
            self.speed2 = self.speed.replace("\r","")
            self.cliout.append(self.speed2)
 
 
        self.out5 = self.spsessions[0].execute("show interface %s" % intf)    
        self.m4 = re.search('Duplex:\s+(.*)', self.out5)
        if self.m4 != None:
            self.duplex = self.m4.group(1)
            self.duplex2 = self.duplex.replace("\r","")
            self.cliout.append(self.duplex2)

        self.out6 = self.spsessions[0].execute("show interface %s" % intf)    
        self.m5 = re.search('MTU:\s+(.*)', self.out6)
        if self.m5 != None:
            self.mtu = self.m5.group(1)
            self.mtu2 = self.mtu.replace("\r","")
            self.cliout.append(self.mtu2)
        
        self.out7 = self.spsessions[0].execute("show interface %s" % intf)    
        self.m6 = re.search('Admin up:\s+(.*)', self.out7)
        if self.m6 != None:
            self.admin = self.m6.group(1)
            self.admin2 = self.admin.replace("\r","")
            self.cliout.append(self.admin2)        
        
        self.out8 = self.spsessions[0].execute("show interface %s" % intf)    
        self.m7 = re.search('Link up:\s+(.*)', self.out8)
        if self.m7 != None:
            self.link = self.m7.group(1)
            self.link2 = self.link.replace("\r","")
            self.cliout.append(self.link2)                
        
        self.step.genInfo("cliout = %s" % self.cliout)
        #applianceShellToCli(self.spsessions[spnum])
        
        return self.cliout        
        
        

    def getAllApplianceId(self):
        self.spA = getGmsRestSession(GmsRestURL.APPLIANCE)
        self.spids = []
        for a in range(len(self.spA)):
            self.b1 = self.spA[a]["id"]
            self.spids.append(self.b1)
            
        self.step.genInfo(json.dumps(self.spids, indent=4))
        return self.spids



    def getGMS_intf_label_id(self, name10):
        # go to gms, give interface label name and find the id of the interface label.
        self.flag1 = 0
        self.ldic = getGmsRestSession(GmsRestURL.GMS_INTERFACELABELS)
        self.step.genInfo(json.dumps(self.ldic, indent = 4))  
        for key in list(self.ldic['wan'].keys()):            
            if self.ldic['wan'][key]['name'] == name10:
                self.foundId = key
                self.flag1 = 1
                self.step.genInfo(" %s id is %s " % (name10, key))
                break
        return self.foundId          


 
    def settingLogLevel(self):
        self.step.genStep("Setting Log Level to Info.")
        data = {
            "threshold_size": 52428800,
            "keep_number": 30,
            "min_priority": "Notice",
            "auditlog": "local0",
            "flow": "local2",
            "system": "local1"
        }
        ret = appliancePostBySp(RestURL.LOGGING_CONFIG, data, self.sps[0])
        #ret1 = appliancePostBySp(RestURL.LOGGING_CONFIG, data, self.sps[1])
        #ret2 = appliancePostBySp(RestURL.LOGGING_CONFIG, data, self.sps[2])
        self.step.genStep("Wait for 10s for setting the log to Info.")
        time.sleep(10)


    def configLabelsOnSP(self):
        self.step.genStep('Configure Interface labels on appliances')
        for i, sess in enumerate(self.spsessions):
            script = self.sps[i]['init_script'].split('\r\n')
            create_cmd = [x for x in script if 'system router' in x and 'outbound-max-bw' in x]
            self.step.genInfo('create_cmd are %s' % create_cmd)
            route_name_wan = [create_cmd[0].split()[2], create_cmd[1].split()[2]]
            route_name_lan = [create_cmd[2].split()[2], create_cmd[3].split()[2]]
            # rtr1-lan0, rtr2-lan1, rtr3-wan0, rtr4-wan1
            wan_ips = [create_cmd[0].split()[4], create_cmd[1].split()[4]]
            lan_ips = [create_cmd[2].split()[4], create_cmd[3].split()[4]]
            for j in range(2):
                sess.execute("system router %s ip %s label %s" % (route_name_lan[j], lan_ips[j], self.lan_labels[self.drive_data['lan_labels'][1]]))

            response_tmp = sess.execute("system router %s ip %s label %s" % (route_name_wan[0], wan_ips[0], self.wan_labels[self.drive_data['wan_labels'][0]]))
            loop_time = 0
            while 'not a valid label' in response_tmp:
                time.sleep(20)
                loop_time = loop_time + 1
                response_tmp = sess.execute("system router %s ip %s label %s" % (route_name_wan[0], wan_ips[0], self.wan_labels[self.drive_data['wan_labels'][0]]))
                if loop_time == 20:
                    self.step.genInfo("Config wan0 label failed.")
                    assert_false('not a valid label' in response_tmp)

            response_tmp = sess.execute("system router %s ip %s label %s" % (route_name_wan[1], wan_ips[1], self.wan_labels[self.drive_data['wan_labels'][1]]))
            loop_time = 0
            while 'not a valid label' in response_tmp:
                time.sleep(20)
                loop_time = loop_time + 1
                response_tmp = sess.execute("system router %s ip %s label %s" % (route_name_wan[1], wan_ips[1], self.wan_labels[self.drive_data['wan_labels'][1]]))
                if loop_time == 20:
                    self.step.genInfo("Config wan1 label failed.")
                    assert_false('not a valid label' in response_tmp)

            sess.execute("shaper outbound wan max-bandwidth 10000000")
            sess.execute("shaper inbound wan max-bandwidth 10000000")



    def configOverlay2(self, data=""):
        # Config label
        #self.configLabelsOnSP()
        # Add acl
        self.acl_name = "anytraffic"
        self.step.genInfo("create acl on both appliances.")
        
        acldata = {
            "anytraffic": {
            "entry": {
                "10": {
                "self": 10,
                "comment": "",
                "gms_marked": False,
                "permit": True
                    }
                }
            }
        }
        
        #appliancePostBySp(RestURL.ACLS, acldata, self.spsessions[0])
        #appliancePostBySp(RestURL.ACLS, acldata, self.sps[0])
        #appliancePostBySp(RestURL.ACLS, acldata, self.sps[1])
        #for spsession in self.spsessions:
        #    spsession.execute('no access-list %s 10' % self.acl_name)
        #    spsession.execute("access-list %s 10 permit matchstr any" % self.acl_name)
        
        #self.gmsrest.removeApplyOverlay()
        #self.gmsrest.delOverlays()
        #deleteTunnel(self.spsessions)
        if data == "":
            data = {"name": "test_overlay", "match": {"acl":self.acl_name},
                    "useBackupOnBrownout": False,  # Blackout:False ; Brownout:True
                    "overlayFallbackOption": 1,  # 1-Pass through, 3-Drop
                    "bondingPolicy": 1,
                    "wanPorts": {"primary": [str(self.mpls1_id)],  # ,str(self.wan_labels[self.drive_data['wan_labels'][1]])
                                "backup": [],
                                }
                    }
        self.ol_id = self.gmsrest.addOverlay(data)
        appliances = getGmsRestSession(GmsRestURL.APPLIANCE)
        nepks_selected = [x['nePk'] for x in [x for x in appliances if x['hostName'] in self.sp_names]]
        self.gmsrest.addApplyOverlays(nepk=nepks_selected, overlayid=self.ol_id)
        

    def cleanup_Hubs(self, ids):
        for a in ids:
            postGmsRestSession(GmsRestURL.APPLIANCE_NETWORKROLEANDSITE % a, {"id": a, "networkRole": 0})

    def configOverlay(self):
        deleteTunnel(self.spsessions)
        bonding_policy_map = {"1": "High availability",
                              "2": "High quality",
                              "3": "High throughput",
                              "4": "High efficiency"}
        self.acl_name = "anyacl"
        self.acl1 = "defacl"
        self.ol_name = "test_ol"
        self.ol_name1 = "test_ol1"
        
        self.step.genInfo("create acl on both appliances.")
        
        acldata =    {"data":
            {"anyacl":
	            {"entry":
		            {"10":
			            {"comment":"",
				         "permit":True}}}},
				         "options":
				             {"merge":False,"delDependent":True}}
               
        appliancePostBySp(RestURL.ACLS, acldata, self.sps[0])
        appliancePostBySp(RestURL.ACLS, acldata, self.sps[1])        
               
        self.sp_id = list(filter(lambda x: x['hostName'] == self.sps[0]['name'], getGmsRestSession(GmsRestURL.APPLIANCE)))[0]['id']
        #if self.beyond_87:
        self.cleanup_Hubs(self.ids)        
               
        #if self.beyond_87:
            # Set hub
        self.step.genStep("Restore all appliances to Role Mesh.")
        postGmsRestSession(GmsRestURL.APPLIANCE_NETWORKROLEANDSITE % self.sp_id, {"id": self.sp_id, "networkRole": 0})
        self.step.genStep("Set appliance %s to Role Hub." % self.sp_id)
        postGmsRestSession(GmsRestURL.APPLIANCE_NETWORKROLEANDSITE % self.sp_id, {"id": self.sp_id, "networkRole": 1})

 
        self.boost = False
        self.bonding_policy = 1
        self.step.genStep("Add a new overlay '%s' with link bonding policy set as %s and apply it to appliances." % (self.ol_name, bonding_policy_map[str(self.bonding_policy)]))
       
        overlay_data = {"name": self.ol_name,
                        "topology": {"topologyType": 2, "hubs": [self.sp_id], "useRegions": False},
                        "match": {"acl": self.acl_name},
                        "useBackupOnBrownout": False,  # Blackout:False ; Brownout:True
                        "bondingPolicy": self.bonding_policy,
                        "boostTraffic": self.boost,
                        "overlayFallbackOption": "1",  # 1:Passthrough 3:Drop
                        "wanPorts": {"primary": [self.wan_labels[self.drive_data['wan_labels'][0]]],
                                     "backup": []},
                        "trafficClass": "1", "lanDscp": "trust-lan", "wanDscp": "trust-lan",
                        "internetPolicy": {"policyList": ["backhaul_via_overlay", "local_breakout"],
                                           "localBreakout": {
                                               "primary": [self.wan_labels[self.drive_data['wan_labels'][0]]],
                                               "backup": []}}
                        }



        self.ol_id = self.gmsrest.addOverlay(overlay_data)

        time.sleep(40)
        appliances = getGmsRestSession(GmsRestURL.APPLIANCE)
        self.step.genInfo("THE LIST OF APPLIANCES: ")
        self.step.genInfo(json.dumps(appliances, indent=3))
        nepks_selected = [x['nePk'] for x in [x for x in appliances if x['hostName'] in self.sp_names]]
        self.step.genStep("  ** Apply BIO to appliances **  ")
        self.gmsrest.addApplyOverlays(nepk=nepks_selected, overlayid=self.ol_id)
  
        self.step.genStep("Wait for 90 secs for tunnel to establish.")
        time.sleep(90)
        self.flag2 = 0
        for x in range(3):
            self.a1 = self.spsessions[0].execute("show tunnel summary")
            self.m1 = re.search(r'tunnel_\d+', self.a1)
            if self.m1 == None:
                self.gmsrest.addApplyOverlays(nepk=nepks_selected, overlayid=self.ol_id)
                self.step.genInfo(" Not found tunnel, apply again, wait another 90 minutes. ")
                time.sleep(90)
            else:
                self.flag2 = 1
                break        
        
        if self.flag2 != 1:
            raise AssertionError(" Can not find tunnels in appliance. ")
            
        self.a1 = self.spsessions[0].execute("show tunnel summary")
        #self.step.genInfo(json.dumps(self.a1, indent=4))
        y = 0
        self.flag=0
        for x in range(5):        
            self.a2 = re.findall(r'tunnel_\d+', self.a1)  
            self.n1 = re.search(r'Down', self.a2[0])           
            if self.n1 == None:
                self.flag0 = 1
                break
            else:
                time.sleep(15)            
        if self.flag0 == 0:
            raise AssertionError("Tunnels are not up. ")        
        # self.step.genStep("Verify 2 tunnels are applied by overlay on ecxl.")
        # self.verifyTunnelsUpCount([self.spsessions[0]], max_tun=2)
        # self.step.genStep("Verify 6 tunnels are applied by overlay on sp.")
        # self.verifyTunnelsUpCount([self.spsessions[0]], max_tun=6)
        







    def tearDown(self):
        self.acl_name = "anyacl"
        self.acl_name1 = "anyacl1"
        self.acl_name2 = "anyacl2"
        self.acl1 = "defacl"
        
        try:
            self.gmsrest.removeApplyOverlay()
            self.gmsrest.delOverlays()
            self.spsessions[0].execute((("no subnet 0.0.0.0/0")))
            self.spsessions[1].execute((("no subnet 0.0.0.0/0")))
            self.spsessions[2].execute((("no subnet 0.0.0.0/0")))
            for sess in self.spsessions:
                deleteRoutePolicies(sess)
                sess.execute('bgp disable')
            self.step.genStep('Restore all settings.')
            #self.step.genStep('Stop device to disable Spirent BGP')
            self.stc.perform('deviceStop')
            self.stc.sleep(10)
            self.step.genStep("Release the ports.")
            self.stc.perform('detachPorts')
            time.sleep(15)
            self.stc.apply()
            self.stc.sleep(15)
            self.step.genStep("Release the ports, disconnect from the chassis' and reset the in-memory configuration.")
            self.stc.perform('chassisDisconnectAll')
            self.stc.perform('resetConfig')
            self.step.genStep("Wait for 90s, release the avalanche ports.")
            time.sleep(90)
            self.win_sessions[0].close()
            # self.deleteAppDefinition()
            if self.beyond_87:
                # Set hub
                self.step.genStep("Restore all appliances to Role Mesh.")
                postGmsRestSession(GmsRestURL.APPLIANCE_NETWORKROLEANDSITE % self.sp_id, {"id": self.sp_id, "networkRole": 0})
            cmd = ["no access-list %s" % self.acl_name,
                   "no access-list %s" % self.acl_name1,
                   "no access-list %s" % self.acl_name2,
                   "no access-list %s" % self.acl1]
            list(map(lambda x: self.spsessions[0].execute(x), cmd))
            list(map(lambda x: self.spsessions[1].execute(x), cmd))
            list(map(lambda x: self.spsessions[2].execute(x), cmd))
            clearAllTgInfos(self.tgs_info)
            list(map(lambda x: x.close(), self.spsessions))
            #self.cleanup_Hubs()
        
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)

        self.spsessions[0].close
        self.spsession_shell.close()
        self.spsession_shell1.close()

