from api.cli.flowscli import FlowsCli
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *
from api.common.cli_dependency import *
from testsuites.system.common.Flowlib import *
from testsuites.system.common.system_helpers import FlowsHelpers
from testsuites.system.common.system_mega_tun_helpers import *
from testsuites.system.common.spirent_helpers import *
from api.common.vrcli import *
from StcPython import StcPython
#from testsuites.system.common.OSPF_SP_lib import *
#from testsuites.system.common.OSPF_VR_lib import *
import pdb
import os
import sys
import random, time, re
from api.common.gms_dependency import *
from testsuites.system.common.system_helpers import FlowsHelpers
from testsuites.system.common.system_helpers import ChangeApplianceModeHelpers
from api.cli.flowscli import FlowsCli




#os.environ['PYTHONPATH']='/home/jenkins/Spirent/Spirent_TestCenter_5.19/Spirent_TestCenter_Application_Linux/API/Python:/home/jenkins/workspace/cindy_test/tools:/home/jenkins/workspace/cindy_test/selenium/tools/:/home/jenkins/workspace/cindy_test/sdwan_vm_deploy/utilities/'
#from StcPython import StcPython

class SystemHardwareGENMgmt0Temp(FlowsHelpers, unittest.TestCase):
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
        self.drive_data = LoadDriveData.getDriveData(os.path.dirname(sys.modules[self.__class__.__module__].__file__) + "/drivedata.csv")
        self.step.genInfo(" ====================== drive data ======================= ")
        #self.step.genInfo(self.drive_data["appliance_name"])
        #self.sp_names = self.drive_data["appliance_name"]
        self.step.genInfo(self.drive_data["appliance_name_nomgmt0"])
        self.sp_names = self.drive_data["appliance_name_nomgmt0"]
        self.mgmt0 = "%s" % self.drive_data["appliance_mgmt0_ip"][0]    
        self.mgmt0_nexthop = "%s" % self.drive_data["appliance_mgmt0_nexthop_ip"][0]
        self.mgmt1 = "%s" % self.drive_data["appliance_mgmt1_ip"][0]
        self.mgmt1_nexthop = "%s" % self.drive_data["appliance_mgmt1_nexthop_ip"][0]
        self.mgmt1_mask = "%s" % self.drive_data["appliance_mgmt1_mask"][0]
        self.app_neid = "%s" % self.drive_data["appliance_NEID"][0]
        self.hostname = "%s" % self.drive_data["Hostname"][0]  
        self.step.genInfo("mgmt0 ip = %s" % self.mgmt0)
        self.step.genInfo("mgmt0 nexthop ip = %s" % self.mgmt0_nexthop)
        self.step.genInfo("mgmt1 ip = %s" % self.mgmt1)
        self.step.genInfo("mgmt1 nexthop ip = %s" % self.mgmt1_nexthop)
        self.step.genInfo("mgmt1 mask = %s" % self.mgmt1_mask)
        self.step.genInfo("app_neid = %s" % self.app_neid)
        self.step.genInfo("hostname = %s" % self.hostname)
        self.step.genInfo(" ===================== drive data end ==================== ")
        #self.sp_names = ['NSS2-ECSP']
        #self.sp_names = ['NSS2-ECLH']         
        #self.sp_names = ['NSS2-ecxlp25G']
        #self.sp_names = ['NSS2-ECXLH']
        #self.sp_names = ['NSS2-ecxs1']
        #self.sp_names = ['NSS2-eclp']
        self.step.genInfo(" The appliance under test is = %s " % self.sp_names[0])
        self.skip_errors = True
        
        # appliances eclb is hub, ecxl,ecxlp are spokes.
        self.init()
        self.sps = []
        for name in self.sp_names:
            sp_conf = ApMgmGlobals.getApplianceByIndex(name)
            self.sps.append(sp_conf)
        self.spsessions = [ApplianceSession(x) for x in self.sps]
        #self.spsession_shell = ApplianceSession(self.sps[0])
        #applianceCliToShell(self.spsession_shell)
        self.spsession_shell1 = ApplianceSession(self.sps[0])
        applianceCliToShell(self.spsession_shell1)
        self.spsessions[0].flush()
        self.spsession_shell1.flush()
                    
        self.gmsrest = GmsRest()
        self.fCli = FlowsCli()
        #self.gmsrest.removeApplyOverlay()
        #self.gmsrest.delOverlays()
        #self.gmsrest.renameInterfaceLabels()
        #self.lan_labels = self.gmsrest.getLANLabels()
        #self.wan_labels = self.gmsrest.getWANLabels()
        #configLocalSubnetsSharing(self.spsessions[0], status="enable", side='both')
        #configLocalSubnetsSharing(self.spsessions[1], status="enable", side='both')
        self.spsessions[0].execute("system auto-subnet bgp-redistribute enable")
        self.spsessions[0].execute("system auto-subnet ospf-redistribute enable")

        
        #self.tb_params = ApMgmGlobals.getTestbed().testbed['parameters']
        #self.step.genInfo(json.dumps(self.tb_params, indent=4))        
                              

        self.settingLogLevel()
        
        #self.app_neid = self.get_ne_id(self.sp_names[0])
        #self.app_neid = "4.NE"
        self.step.genInfo(" %s nePk : %s" % (self.sp_names[0], self.app_neid))
        
        self.intf10 = self.getAll_InterfaceName()
        self.step.genInfo(" all interface names = %s" % self.intf10)
        self.intf20Mgmt = self.getAll_InterfaceName()
        self.step.genInfo(" first intf20Mgmt = %s" % self.intf20Mgmt)
        self.intf30Mgmt1 = self.getAll_InterfaceName()
        self.step.genInfo(" first intf30Mgmt1= %s" % self.intf30Mgmt1)
        self.intf40Mgmt0 = self.getAll_InterfaceName()
        self.step.genInfo(" first intf40Mgmt0= %s" % self.intf40Mgmt0)
        self.onlylan = []
        self.testlan = []
        self.onlywan = []
        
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
       
        #self.step.genInfo(" =========== onlywan ===================== ")
        self.step.genInfo("onlywan = %s" % self.onlywan)
        #self.step.genInfo(" =========== onlywan ===================== ")       
       
        #self.onlylan = self.testlan
        self.step.genInfo("onlylan = %s" % self.onlylan)   
        #self.step.genInfo("before = %s " % self.intf10)        
        #self.intf20Mgmt = self.intf10
        #self.step.genInfo("after 1 = %s " % self.intf10)
        #self.mgmt1Ip = self.get_mgmt1_Interface()
        self.intf20Mgmt.append("mgmt0")
        self.intf20Mgmt.append("mgmt1")
        self.intf30Mgmt1.append("mgmt1")
        self.intf40Mgmt0.append("mgmt0")
        self.step.genInfo("final intf10 = %s " % self.intf10)
        self.step.genInfo("final intf20Mgmt = %s " % self.intf20Mgmt)
        self.step.genInfo("final intf30Mgmt1 = %s " % self.intf30Mgmt1)
        self.step.genInfo("final intf40Mgmt0 = %s " % self.intf40Mgmt0)

        #self.mgmt0, self.mgmt0_mask, self.mgmt1, self.mgmt1_mask = self.get_mgmt0_mgmt1_ip()
        self.get3part = self.get3part(self.mgmt0)
        self.step.genInfo(" get3part = %s " % self.get3part)  
        
        #self.step.genInfo("mgmt0  = %s" % self.mgmt0)
        #self.step.genInfo("mgmt1  = %s" % self.mgmt1)
        
        
        out1 = applianceGetBySp(RestURL.SPPORTAL_CONFIG, self.sps[0])
        self.step.genInfo(json.dumps(out1, indent=4))
        self.portal_account = out1["registration"]["account"]
        self.portal_key = out1["registration"]["key"]
        self.step.genInfo(" portal_account = %s" % self.portal_account)
        self.step.genInfo(" portal_key = %s" % self.portal_key)
        out2 = applianceGetBySp(RestURL.GMS_REACHABILITY, self.sps[0])
        self.step.genInfo(json.dumps(out2, indent=4))
        for key in list(out2.keys()):
            self.m100 = re.search('\d+\.\d+\.\d+\.\d+', key)
            if self.m100 != None:
                self.orch_ip = self.m100.group()
                break
        self.step.genInfo(" orchestrator ip = %s " % self.orch_ip)        
        
        self.mr = self.get_management_routes()
        self.step.genInfo(" ================ OUTPUT of DEFAULT MGMT0 ROUTE ============== ")
        self.step.genInfo(json.dumps(self.mr, indent=4))        
        
        #self.gotit = self.check_default_Mgmt0_route(self.mr)
        #if len(self.gotit) != 0:
        #    self.step.genInfo(" HAS DEFAULT MGMT0 ROUTE. ")
        #else:
        #    self.step.genInfo(" CAN NOT FIND DEFAULT MGMT0 ROUTE. ")
            #raise AssertionError(" CAN NOT FIND DEFAULT MGMT0 ROUTE. ")        
   

    def get_mgmt0_mgmt1_ip(self):
        self.mr = applianceGetBySp(RestURL.NETWORK_ROUTES, self.sps[0])
        self.step.genInfo(json.dumps(self.mr,indent=4))
        flag1 = flag2 = flag3 = flag4 = 0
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
        self.step.genInfo(json.dumps(self.mr,indent=4))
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
        self.step.genInfo(self.defaultmgmt0)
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
            if self.m1 != None:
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
            if self.m2 != None:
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
            if m3 != None:
                self.k3 = m3.group(1)
                self.v3 = m3.group(2)             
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
        #self.step.genInfo(self.aout2)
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
        applianceCliToShell(self.spsessions[0])
        self.out1 = self.spsessions[0].execute("sc show run full | grep 'mgmt1 ip address'")
        applianceShellToCli(self.spsessions[0]) 
        self.m1 = re.search(r'\d+\.\d+\.\d+\.\d+', self.out1)
        if self.m1 != None:
            self.mgmt1Ip = self.m1.group()
        else:
            raise AssertionError(" Not able to find mgmt1 ip address. ")
        return self.mgmt1Ip
        
                
        
    def get_rtr_ip_nexthop(self, intf):
        applianceCliToShell(self.spsessions[0])
        self.out1 = self.spsessions[0].execute("sc show run full | grep -A 2 'create interface %s'" % intf)
        self.m1 = re.search(r'rtr\d', self.out1)
        if self.m1 != None:
            self.rtrNum = self.m1.group()
        else:
            raise AssertionError(" No rtr number .")
        self.out2 = self.spsessions[0].execute("sc show run full | grep '%s ip' | awk '{if(NR == 1) print $0}'" % self.rtrNum)
        self.m2 = re.search(r'ip\s+(\d+\.\d+\.\d+\.\d+).*nexthop\s(\d+\.\d+\.\d+\.\d+)', self.out2)
        if self.m2.group(1) != None:
            self.ip1 = self.m2.group(1)
        else:
            raise AssertionError(" No ip address configed .")
        if self.m2.group(2) != None:
            self.nexthop1 = self.m2.group(2)        
        else:
            raise AssertionError(" No nexthop ip . ")        
        applianceShellToCli(self.spsessions[0]) 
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



    def tranceiver_interface_detail(self, interf):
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
        self.step.genInfo(json.dumps(out1, indent=4))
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
        #self.step.genInfo(json.dumps(intout, indent=4))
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
        self.flag = 0
        applianceCliToShell(self.spsessions[spnum])
        for x in range(12):
            time.sleep(5)
            self.out1 = self.spsessions[spnum].execute("sc show subnet | grep '%s' | awk {'print $1'}" % route)
            if len(self.out1) > 0:
                self.flag = 1
                self.step.genInfo(" Found the route %s" % route)
                break
            else:
                self.step.genInfo("Still not found %s in %s" % (route, self.sp_names[spnum]))
        applianceShellToCli(self.spsessions[spnum])    
        return self.flag
        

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
        self.spsessions[0] = sphandle
        self.spsessions[0].execute('config t')
        self.spsessions[0].execute('reset factory')
        time.sleep(2)
        self.spsessions[0].execute('reboot')
        self.step.genInfo(" Waiting SP1 rebooting .... ")
        time.sleep(600)
        self.spsessions[0].close()
        self.spsessions[0] = ApplianceSession(self.sps[0])
        out2 = self.spsessions[0].execute('show version')
        self.step.genInfo(out2)
        return self.spsessions[0]



    def emptydb_rebootSP(self, sphandle):
        self.spsessions[0] = sphandle
        self.spsessions[0].execute('config t')
        self.spsessions[0].execute('reboot empty-db')
        time.sleep(2)
        #self.spsessions[0].execute('reboot')
        self.step.genInfo(" Waiting SP1 rebooting .... ")
        time.sleep(240)
        self.spsessions[0].close()
        self.spsessions[0] = ApplianceSession(self.sps[0])
        out2 = self.spsessions[0].execute('show version')
        self.step.genInfo(out2)
        return self.spsessions[0]



    def rebootSP(self, sphandle):
        self.spsessions[0] = sphandle
        self.spsessions[0].execute('config t')
        self.spsessions[0].execute('write mem')
        time.sleep(2)
        self.spsessions[0].execute('reboot')
        self.step.genInfo(" Waiting SP1 rebooting .... ")
        time.sleep(240)
        self.spsessions[0].close()
        self.spsessions[0] = ApplianceSession(self.sps[0])
        out2 = self.spsessions[0].execute('show version')
        self.step.genInfo(out2)
        return self.spsessions[0]




    def ping_output(self, spnum, ipa):
        applianceCliToShell(self.spsessions[spnum])
        self.spsessions[spnum].execute("rm -f temp1")
        time.sleep(3)
        self.spsessions[spnum].execute("ping -c 30 %s > temp1" % ipa)
        time.sleep(30)
        self.out1 = self.spsessions[spnum].execute("cat temp1 | grep '20 received'")        
        self.step.genInfo(self.out1)
        self.step.genInfo(len(self.out1))
        self.length = len(self.out1)
        applianceShellToCli(self.spsessions[spnum])
        return self.length

    def show_transceiver_cli(self, spnum, intfname):
        self.dic = {}
        applianceCliToShell(self.spsessions[spnum])
        
        self.out1 = self.spsessions[0].execute("sc show transceiver | grep %s " % intfname)
        #self.out1 = self.spsessions[0].execute("cat temp1 | awk '{print %0}'")
        self.step.genInfo(" ======================= ")
        self.step.genInfo(self.out1)
        #self.len1 = len(self.out1)
        #self.step.genInfo(self.len1)
        self.step.genInfo(" ======================= ")        
        
        self.out2 = self.out1.split(' ')
        self.step.genInfo(json.dumps(self.out2, indent=4))
        for x in self.out2:
            self.step.genInfo(x)
        
        self.temp1 = []
        for x in self.out2:
            if len(x) != 0:
                self.temp1.append(x)
        self.step.genInfo("self.temp1 = %s" % self.temp1)
        self.dic["type"] = self.temp1[1]
        self.dic["part_number"] = self.temp1[2]
        self.dic["revision"] = self.temp1[3]
        self.dic["serial_number"] = self.temp1[4]
        self.dic["speed"] = self.temp1[5]
        self.dic["length_1"] = self.temp1[6]
        self.dic["length_2"] = self.temp1[7]
        self.dic["supported"] = self.temp1[8]
        self.step.genInfo(json.dumps(self.dic, indent=4))
                        
        self.step.genInfo(json.dumps(self.dic, indent=4))
        applianceShellToCli(self.spsessions[spnum])
        return self.dic
        
        
        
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



    def show_interface(self, spnum, intf):
        time.sleep(10)
        for z1 in range(30):
            self.go1 = self.spsession_shell1.execute("sc show interface %s| grep 'Speed:'" % intf)
            self.g1 = re.search(r'UNKNOWN', self.go1) 
            if self.g1 != None:
                self.step.genInfo(" speed is unknown ")
                time.sleep(10)
            else:
                break    
        self.c1 = self.c2 = self.c3 = 0
        self.cliout = []
        applianceCliToShell(self.spsessions[spnum])
        self.out1 = self.spsessions[0].execute("sc show interface %s" % intf)
        self.step.genInfo(" ======================= ")
        self.step.genInfo(self.out1)
        self.len1 = len(self.out1)
        self.step.genInfo(self.len1)
        self.step.genInfo(" ======================= ")
        
        self.m0 = re.search('Unknown interface', self.out1)
        if self.m0 != None:
            raise AssertionError(" %s interface %s does not exist. " % (self.sp_names[0], intf))
        if len(self.out1) > 25:
            self.c1 = 1
        elif len(self.out1) <= 25:
            raise AssertionError(" show interface %s, cli output has nothing return. " % intf)
        
        self.out2 = self.spsessions[0].execute("sc show interface %s | grep 'HW address:'" % intf)          
        self.m1 = re.search('HW address:\s+(.*)', self.out2)
        if self.m1 != None:
            self.mac = self.m1.group(1)
            self.cliout.append(self.mac)
            self.c2 = 1
        else:
            self.c2 = 0
            
        self.out3 = self.spsessions[0].execute("sc show interface %s | grep 'IP address:'" % intf)
        self.m2 = re.search('IP address:\s+(.*)', self.out3)
        if self.m2 != None:
            self.ipa = self.m2.group(1)
            self.cliout.append(self.ipa)
            self.c3 = 1
        else:
            self.c3 = 0
            
        self.out4 = self.spsessions[0].execute("sc show interface %s | grep 'Speed:'" % intf)    
        self.m3 = re.search('Speed:\s+(.*)', self.out4)
        if self.m3 != None:
            self.speed = self.m3.group(1)
            self.cliout.append(self.speed)
 
 
        self.out5 = self.spsessions[0].execute("sc show interface %s | grep 'Duplex:'" % intf)    
        self.m4 = re.search('Duplex:\s+(.*)', self.out5)
        if self.m4 != None:
            self.duplex = self.m4.group(1)
            self.cliout.append(self.duplex)

        self.out6 = self.spsessions[0].execute("sc show interface %s | grep 'MTU:'" % intf)    
        self.m5 = re.search('MTU:\s+(.*)', self.out6)
        if self.m5 != None:
            self.mtu = self.m5.group(1)
            self.cliout.append(self.mtu)
        
      
        applianceShellToCli(self.spsessions[spnum])
        
        if self.c1 == 1 and self.c2 == 1 and self.c3 == 1:
            self.step.genInfo(" %s has mac, ip address, speed , duplex, mtu return " % intf)
            return self.cliout
        else:
            raise AssertionError(" Missing mac or ip address or speed or duplex or mtu. ")
        

    def show_interface_1(self, spnum, intf):
        time.sleep(10)
        for z1 in range(30):
            self.go1 = self.spsession_shell1.execute("sc show interface %s| grep 'Speed:'" % intf)
            self.g1 = re.search(r'UNKNOWN', self.go1)
            if self.g1 != None:
                self.step.genInfo(" speed is unknown ")
                time.sleep(10)
            else:
                break
        self.c1 = self.c2 = self.c3 = 0
        self.cliout = []
        applianceCliToShell(self.spsessions[spnum])
        self.out1 = self.spsessions[0].execute("sc show interface %s" % intf)
        self.step.genInfo(" ======================= ")
        self.step.genInfo(self.out1)
        self.len1 = len(self.out1)
        self.step.genInfo(self.len1)
        self.step.genInfo(" ======================= ")
        
        self.m0 = re.search('Unknown interface', self.out1)
        if self.m0 != None:
            raise AssertionError(" %s interface %s does not exist. " % (self.sp_names[0], intf))
        if len(self.out1) > 25:
            self.c1 = 1
        elif len(self.out1) <= 25:
            raise AssertionError(" show interface %s, cli output has nothing return. " % intf)
        
        self.out2 = self.spsessions[0].execute("sc show interface %s | grep 'HW address:'" % intf)          
        self.m1 = re.search('HW address:\s+(.*)', self.out2)
        if self.m1 != None:
            self.mac = self.m1.group(1)
            self.cliout.append(self.mac)
            self.c2 = 1
        else:
            self.c2 = 0
            
        self.out3 = self.spsessions[0].execute("sc show interface %s | grep 'IP address:'" % intf)
        self.m2 = re.search('IP address:\s+(.*)', self.out3)
        if self.m2 != None:
            self.ipa = self.m2.group(1)
            self.cliout.append(self.ipa)
            self.c3 = 1
        else:
            self.c3 = 0
            
        self.out4 = self.spsessions[0].execute("sc show interface %s | grep 'Speed:'" % intf)    
        self.m3 = re.search('Speed:\s+(.*)', self.out4)
        if self.m3 != None:
            self.speed = self.m3.group(1)
            self.cliout.append(self.speed)
 
 
        self.out5 = self.spsessions[0].execute("sc show interface %s | grep 'Duplex:'" % intf)    
        self.m4 = re.search('Duplex:\s+(.*)', self.out5)
        if self.m4 != None:
            self.duplex = self.m4.group(1)
            self.cliout.append(self.duplex)

        self.out6 = self.spsessions[0].execute("sc show interface %s | grep 'MTU:'" % intf)    
        self.m5 = re.search('MTU:\s+(.*)', self.out6)
        if self.m5 != None:
            self.mtu = self.m5.group(1)
            self.cliout.append(self.mtu)
        
        self.out7 = self.spsessions[0].execute("sc show interface %s | grep 'Admin up:'" % intf)    
        self.m6 = re.search('Admin up:\s+(.*)', self.out7)
        if self.m6 != None:
            self.mtu = self.m6.group(1)
            self.cliout.append(self.mtu)        
        
        self.out8 = self.spsessions[0].execute("sc show interface %s | grep 'Link up:'" % intf)    
        self.m7 = re.search('Link up:\s+(.*)', self.out8)
        if self.m7 != None:
            self.mtu = self.m7.group(1)
            self.cliout.append(self.mtu)                
        
      
        applianceShellToCli(self.spsessions[spnum])
        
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
            "min_priority": "Info",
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
               
        self.sp_id = [x for x in getGmsRestSession(GmsRestURL.APPLIANCE) if x['hostName'] == self.sps[0]['name']][0]['id']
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
        







    def AAtearDown(self):
        self.acl_name = "anyacl"
        self.acl_name1 = "anyacl1"
        self.acl_name2 = "anyacl2"
        self.acl1 = "defacl"
        
        try:
            self.gmsrest.removeApplyOverlay()
            self.gmsrest.delOverlays()
            self.spsessions[0].execute(("no subnet 0.0.0.0/0"))
            self.spsessions[1].execute(("no subnet 0.0.0.0/0"))
            self.spsessions[2].execute(("no subnet 0.0.0.0/0"))
            for sess in self.spsessions:
                deleteRoutePolicies(sess)
                sess.execute('bgp disable')
            self.step.genStep('Restore all settings.')
            self.step.genStep('Stop device to disable Spirent BGP')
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



