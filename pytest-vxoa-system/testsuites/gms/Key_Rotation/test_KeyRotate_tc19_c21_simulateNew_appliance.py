import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *
from testsuites.system.common.system_helpers import FlowsHelpers
import pprint


pytestmark = [
    pytest.mark.cindyKeyRotation1,
    pytest.mark.keyCGroup,
    pytest.mark.ipsec_key_rotation
]
class TestKeyRotate_c21_simulateNew_appliance(GmsKeyRotateTemp, unittest.TestCase):
    """
    GMS-21226: empty-db ecva, make ecva a new appliance in gms, gms push down the key and tunnel up.
    author: cindy chao
    """

    def init(self):

        pass 
  

    def test_keyRotate_tc19_c21_simulateNew_appliance(self):
        ecva_mgmt0, ecvb_mgmt0, ecvc_mgmt0 = self.get3ApplianceNE_ID()
        self.ecva_serial, self.ecvb_serial, self.ecvc_serial = self.appliance_serial_numbers_1()
        self.ecva_ne_id, self.ecvb_ne_id, self.ecvc_ne_id = self.appliance_ne_id()
        
        self.remove_BIO_to_3appliance_All()
        self.step.genStep(" Config ipsec key one hour and enable key rotation. ")
        self.enableKeyRotation() 
        
        #self.ecvaSerial = "00-1B-BC-09-B3-87"
        account = "cchao-OSPF"
        
        
        #self.ecva_serial = "00-1B-BC-09-B5-AA"
        #self.ecvb_serial = "00-1B-BC-09-B5-A9"
        #self.ecvc_serial = "00-1B-BC-09-B5-AB"
        
        self.mgmt0Mac = ("00:0C:29:73:E5:C3")
        self.wan0Mac = ("00:0C:29:73:E5:CD")
        self.wan1Mac = ("00:0C:29:73:E5:E1")
        self.lan0Mac = ("00:0C:29:73:E5:D7")
        self.lan1Mac = ("00:0C:29:73:E5:EB")   
       
        # Get new generated key 
        self.step.genStep(" New key generated. ")
        self.ikelessHistory1= getGmsRestSession(GmsRestURL.IKELESSHISTORY)
        self.step.genInfo(" Get key rotation active key stuff. ")
        self.step.genInfo(json.dumps(self.ikelessHistory1, indent=4))
        for key in list(self.ikelessHistory1.keys()):
            if key == "activeSeedId":
                activeId_1 = self.ikelessHistory1[key]
                self.step.genInfo("activeId_1 : %s" % activeId_1)
                continue
            if key == "newSeedId":
                newId_1 = self.ikelessHistory1[key]
                self.step.genInfo("newId_1 : %s" % newId_1)
                continue
            if key == "previousActiveSeedId":
                pre_activeId_1 = self.ikelessHistory1[key]
                self.step.genInfo("pre_activeId_1 : %s" % pre_activeId_1)        
                continue
                           
        if activeId_1 == newId_1:
            raise AssertionError(" There should be a new KEY generated. ")           
       
       
       
       
       
       
        
        # empty-db
        self.rtn1 = self.spsessions[0].execute(" reboot empty-db")
        if "Please try again later" in self.rtn1:
            time.sleep(15)
            self.rtn1 = self.spsessions[0].execute(" reboot empty-db")
                           
        time.sleep(90)       
        
        
        #######################################################
        # after delete account name and key in appliance, delete Down appliance in portal-eng
        #self.delete_appliance()
        
        logger.info('Delete Appliance on Portal')
        self.step.genStep('Delete Appliance on Portal')
        account = "cchao-OSPF"
        approve_vxoa = 1
        portal_host = 'portal.example.com'
        PORTAL_EMAIL = 'contact@example.com'
        PORTAL_PASSWORD = '<set-password>'
        PORTAL_BASE = 'https://' + portal_host + '/portal/apis/rest'

        for z in range(10):
            url = PORTAL_BASE + "/login"
            data = json.dumps({"email": PORTAL_EMAIL, "password": PORTAL_PASSWORD, "mfaCode": ""})
            req1 = urllib.request.Request(url, data, {'Content-Type':'application/json'})
            rsp1 = urllib.request.urlopen(req1)
            cookie = rsp1.info().dict['set-cookie']


            url = PORTAL_BASE + "/account/"
            req2 = urllib.request.Request(url)
            req2.add_header('Cookie', cookie)
            rsp2 = urllib.request.urlopen(req2)
            ret2 = json.loads(rsp2.read())
            acc_id = [x for x in ret2 if x['name'] == account][0]['_id']



            url = PORTAL_BASE + "/appliance/?account=" + acc_id
            req3 = urllib.request.Request(url)
            req3.add_header('Cookie', cookie)
            rsp3 = urllib.request.urlopen(req3)
            ret3 = json.loads(rsp3.read())
        
        
        
            apps = [x for x in ret3 if not x['isGms']]
            down_apps = [x for x in apps if x['socketHealth'].lower() == 'down']
            up_apps = [x for x in apps if x['socketHealth'].lower() == 'up']
            self.step.genInfo(json.dumps(down_apps, indent=4))
            self.step.genInfo(" +++++++++++++++++++++++++++++++++++ ")
            self.a = len(down_apps)
            self.step.genInfo(self.a)
            if len(down_apps) != 0:
                
            #self.step.genInfo(json.dumps(up_apps, indent=4))
                for app in down_apps:
                    url = PORTAL_BASE + "/appliance/" + app['uuid']
                    self.step.genInfo(" ========================================= ")
                    logger.info('Delete appliance on Portal: %s' % app['uuid'])
                    req4 = urllib.request.Request(url)
                    req4.add_header('Cookie', cookie)
                    req4.get_method = lambda: 'DELETE'
                    rsp4 = urllib.request.urlopen(req4)
                break
            else:
                time.sleep(10)
        
        ###########################################################
        # find ecva NEid and delete it in gms
        self.step.genStep(" Delete ECVA in gms. ")
        #apps = getGmsRestSession(GmsRestURL.APPLIANCE)
        #ecva_ne_id = filter(lambda x: x["serial"] == self.ecvaSerial, apps)[0]["id"]
        
        #self.ecva_ne_id, self.ecvb_ne_id, self.ecvc_ne_id = self.appliance_ne_id()
        deleteGmsRestSession(GmsRestURL.APPLIANCE_DELETEFORDISCOVERY_ID % self.ecva_ne_id )
        
        
        ###########################################################
        #regain ecva handle
        self.spsessions[0].close()
        for y in range(10):
            self.spsessions[0] = ApplianceSession(self.sps[0])
            if self.spsessions[0] != None:
                self.step.genInfo(" Getting ecva handle loop : %s" % y)
                break
            else:
                time.sleep(10)
        
        ##########################################################
        # assign mac address
        self.step.genStep(" Assign mac address in ECVA. ")
        for y in range(10):
            self.spsessions[0].execute("interface mgmt0 mac address %s" % self.mgmt0Mac)      
            self.spsessions[0].execute('wr mem') 
            self.spsessions[0].execute("interface wan0 mac address %s" % self.wan0Mac)
            self.spsessions[0].execute("interface lan0 mac address %s" % self.lan0Mac)
            self.spsessions[0].execute("interface wan1 mac address %s" % self.wan1Mac)
            self.spsessions[0].execute("interface lan1 mac address %s" % self.lan1Mac)            
            self.spsessions[0].execute("write mem")
            
            time.sleep(30)
            interFace = ["wan0", "wan1", "lan0", "lan1", ]
            cmd = ["system router rtr3 create interface %s %s" % (interFace[0], interFace[0][0:3]), \
               "system router rtr3 ip %s /24 nexthop %s vlan 0" % (self.sp1_wan0, self.vra3_g1), \
               "system router rtr3 ip %s outbound-max-bw 10000" % (self.sp1_wan0), \
               "system routing inline", "write mem"]
               
            list([self.spsessions[0].execute(x) for x in cmd]) 
            time.sleep(30)
            
            self.spsessions[0].execute('reboot')
            time.sleep(120)
            self.spsessions[0].close()
            for a in range(10):
                self.spsessions[0] = ApplianceSession(self.sps[0])
                if self.spsessions[0] != None:
                    self.step.genInfo(" Repeating getting ecva handle. ")
                    self.step.genInfo(" Getting ecva handle loop number: %s " % a)
                    break
                else:
                    time.sleep(10)
            
            self.mgmt0, self.lan0, self.lan1, self.wan0, self.wan1 = self.check_all_have_mac()
            self.step.genInfo(" ********************************************** ")
            self.step.genInfo("self.mgmt0 : %s  self.lan0 :%s   self.lan1 : %s, self.wan0 : %s, self.wan1 : %s " % (self.mgmt0, self.lan0, self.lan1, self.wan0, self.wan1))
            self.step.genInfo(" ********************************************** ")
            
            if self.mgmt0 == 0 or self.lan0 == 0 or self.lan1 == 0 or self.wan0 == 0 or self.wan1 == 0:
                self.step.genInfo("assign mac address loop %s time " % y)
                self.step.genInfo(" Need to assign mac again. One or some macs are not there. ")
            else:
                self.step.genInfo(" All got mac addresses. ")
                break     
                

        
        #regain ecva handle
        #self.spsessions[0].close()
        #for y in range(10):
        #    self.spsessions[0] = ApplianceSession(self.sps[0])
        #    if self.spsessions[0] != None:
        #        self.step.genInfo(" Getting ecva handle loop : %s" % y)
        #        break
        #    else:
        #        time.sleep(10)
        
        
        ###################################################################
        #self.configureInlineRouteMode_ecva()
        self.step.genStep(" Config ECVA in-line router mode, config wan0. ")
        interFace = ["wan0", "wan1", "lan0", "lan1", ]
        cmd = ["system router rtr3 create interface %s %s" % (interFace[0], interFace[0][0:3]), \
               "system router rtr3 ip %s /24 nexthop %s vlan 0" % (self.sp1_wan0, self.vra3_g1), \
               "system router rtr3 ip %s outbound-max-bw 10000" % (self.sp1_wan0), \
               "system routing inline", "write mem"]
               
        list([self.spsessions[0].execute(x) for x in cmd])        
        
        
        ################################################################
        # config account name and key, portal-eng name
        self.step.genStep(" Config ECVA account name and key in portal-eng. ")
        portal_h = "portal.example.com"
        portal_a = self.tb_params['PORTAL_ACCOUNT']
        portal_k = self.tb_params['PORTAL_KEY']
        spa_cmd1 = ["system auto-subnet add-local-wan enable",
                   "system auto-subnet add-local-lan enable",
                   "internal set modify - /cn/tunneld/portal/config/host value string %s" % portal_h,
                   "internal set modify - /cn/tunneld/portal/config/registration/account value string %s" % portal_a,
                   "internal set modify - /cn/tunneld/portal/config/registration/key value string %s" % portal_k
                   ]
        list([self.spsessions[0].execute(x) for x in spa_cmd1])                
        
        
        self.spsessions[0].execute("write mem")
        time.sleep(10)
        self.spsessions[0].execute("reboot")
        time.sleep(120)
        self.spsessions[0].close()
        for y in range(10):
            self.spsessions[0] = ApplianceSession(self.sps[0])
            if self.spsessions[0] != None:
                self.step.genInfo(" Getting ecva handle loop : %s" % y)
                break
            else:
                time.sleep(10)
        
        
        #############################################################
        # config other interfaces
        #config lan0, lan1, wan1 ip addresses
        self.step.genStep(" Config ecva interfaces ip addresses. ")
        interFace = ["wan0", "wan1", "lan0", "lan1", ]
        cmdAll = ["system router rtr1 create interface %s %s" % (interFace[2], interFace[2][0:3]), \
               "system router rtr1 ip %s /24 nexthop %s vlan 0" % (self.sp1_lan0, self.vra1_g1), \
               "system router rtr2 create interface %s %s" % (interFace[3], interFace[3][0:3]), \
               "system router rtr2 ip %s /24 nexthop %s vlan 0" % (self.sp1_lan1, self.vra2_g1), \
               "system router rtr4 create interface %s %s" % (interFace[1], interFace[1][0:3]), \
               "system router rtr4 ip %s /24 nexthop %s vlan 0" % (self.sp1_wan1, self.vra4_g1), \
               "system router rtr4 ip %s outbound-max-bw 10000" % (self.sp1_wan1), \
               "write mem"]
               
        list([self.spsessions[0].execute(x) for x in cmdAll])       
        time.sleep(30)
        self.spsessions[0].execute('reboot')
        time.sleep(120)
        self.spsessions[0].close()
        for y in range(10):
            self.spsessions[0] = ApplianceSession(self.sps[0])        
            if self.spsessions[0] != None:
                self.step.genInfo(" Getting ecva handle loop : %s" % y)
                break
            else:
                time.sleep(10)
                
                
        #########################################################        
        # approve appliance in portal-eng  
        self.step.genStep(" Approve appliance in portal-eng. ")        
        self.flg2 = 0
        
        for x in range(10):
            time.sleep(10)
            paccounts = getPortalRestSession(PortalRestURL.ACCOUNT)
            acc_id = [x for x in paccounts if x['name'] == "cchao-OSPF"][0]['_id']
            results = getPortalRestSession(PortalRestURL.APPLIANCE_ACCOUNT % acc_id)  
            ecva_serial = self.spsessions[0].execute("show system")
            ecva_s2 = ecva_serial.split("\n")
            for x in ecva_s2:
                self.m1 = re.search(r"System Serial No\.:\s+(.*)", x)
                if self.m1 != None:
                    ecva_s3 = self.m1.group(1)
                               
            app_id = [x for x in results if x["registration"]["serial"] == self.ecva_serial][0]['_id'] 
            postPortalRestSession(PortalRestURL.APPLIANCE_ID % app_id, {"enabled":True,"manuallyEnabled":True})
        
            app_portal_s1 = [x for x in results if x["registration"]["serial"] == self.ecva_serial and x["enabled"] == True and x["manuallyEnabled"] == True]
            if len(app_portal_s1) != 0:
                self.step.genInfo(" Portal-eng approves the appliance. ")
                self.flg2 = 1
                break
            else:
                self.step.genInfo(" Portal-eng does NOT approve the appliance   ")
        
        if self.flg2 == 0:
            raise AssertionError(" Portal-eng may not be able to find the appliance, so not approve ")
        
        
        ############################################################
        # approve appliance in gms
        self.step.genStep(" Approve appliance in gms discovered appliance. ")
        time.sleep(90)
        for a in range(30):
            time.sleep(15)
            discovered = getGmsRestSession(GmsRestURL.APPLIANCE_DISCOVERED)
            self.step.genInfo(" ============================================ ")
            self.step.genInfo(json.dumps(discovered, indent=4))
            self.step.genInfo(" ============================================ ")
            if len(discovered) == 1:
                discovered_appliances = [x for x in discovered if x['applianceInfo']['reachabilityStatus']==1] 
                if len(discovered_appliances) != 0:
                    self.step.genInfo(" discovered_appliances has somthing in there. ")
                    a_id = list_discovered_appliances = [x for x in discovered if x['applianceInfo']['reachabilityStatus']==1][0]["id"]
                    break               
                else:
                    self.step.genInfo(" discovered_appliances has NOTHING in there. ")
                    self.step.genInfo(" Wait new appliance reachable loop number : %s " % a)
                
        self.step.genInfo("New discovered appliance id: %s" % a_id)        
        data = {
                "latitude": 0,
                "longitude": 0
            }
        newapp_ne = postGmsRestSession(GmsRestURL.APPLIANCE_DISCOVERED_APPROVE_ID % a_id, data)
        self.step.genInfo('Successfully approve appliance: %s' % newapp_ne)
        
        time.sleep(180)
        #########################################################
        # 
        
        #for x in range(10):
        #    apps = getGmsRestSession(GmsRestURL.APPLIANCE)
        #    if len(apps) != 4:
        #        self.step.genInfo(" Loop number: %s " % x)
        #        self.step.genInfo(" not all 4 appliance .")
        #        time.sleep(10)                
        #    else:
        #        break
                       
        
        ####################################################
        # config interface label on ecva
        self.step.genStep(" Config ecva wan0, wan1 labels. ")
        self.assignLabelOnInterface(0, "wan0", self.mpls1_id)   
        self.assignLabelOnInterface(0, "wan1", self.inet1_id)
        
        
        self.acl_name = "anything"
        self.step.genStep("Add acl on all appliances.")
        for spsession in self.spsessions:
            spsession.execute('no access-list %s 10' % self.acl_name)
            spsession.execute("access-list %s 10 permit matchstr any" % self.acl_name)
            
            
        # config host name ccospf-ecva
        self.step.genStep(" apply RealTime overlay to appliances. ")
        self.apply_BIO_to_3appliance(1)

        ###################################################
        #
        self.step.genStep(" Make sure all tunnels are up. ")
        self.check_appliance_tunnel(0) 
        self.check_appliance_tunnel(1)
        self.check_appliance_tunnel(2)
        
        
        self.step.genStep(" New key and active key are the same. ")
        isworking = 0
        for x in range(12):
            time.sleep(5)
            self.ikelessHistory1= getGmsRestSession(GmsRestURL.IKELESSHISTORY)
            self.step.genInfo(" Get key rotation active key stuff. ")
            self.step.genInfo(json.dumps(self.ikelessHistory1, indent=4))
            for key in list(self.ikelessHistory1.keys()):
                if key == "activeSeedId":
                    activeId_2 = self.ikelessHistory1[key]
                    self.step.genInfo("activeId_2 : %s" % activeId_2)
                    continue
                if key == "newSeedId":
                    newId_2 = self.ikelessHistory1[key]
                    self.step.genInfo("newId_2 : %s" % newId_2)
                    continue
                if key == "previousActiveSeedId":
                    pre_activeId_2 = self.ikelessHistory1[key]
                    self.step.genInfo("pre_activeId_2 : %s" % pre_activeId_2)        
                    continue
                
            if activeId_2 == newId_2:
                self.step.genInfo(" activeId_2 and newId_2 are the same .")
                isworking = 1
                break
            else:
                self.step.genInfo (" activeId_2 and newId_2 are not the same. ")
                
        self.step.genInfo("newId_1 : %s" % newId_1)
        if isworking == 0:
            if newId_1 != pre_activeId_2:
                self.step.genInfo(" Current new key is different than pre active key. New key is born. Correct. ")
            else:
                raise AssertionError(" New key is not born. Still use the pre activate key. ")            
         

        
        #if isworking == 0:
        #    raise AssertionError(" activeId_2 and newId_2 should not be the same. ")           
        
        time.sleep(120)
        
        self.step.genStep(" New key push down to ECVA, all appliances new and active seed are True. ")
        gotall = 0
        for y in range(600):
            self.appA_hasActiveSeed, self.appA_hasNewSeed, self.appA_detail, self.appB_hasActiveSeed, self.appB_hasNewSeed, self.appB_detail, self.appC_hasActiveSeed, self.appC_hasNewSeed, self.appC_detail = self.get_ikeless_status()
            self.step.genInfo('self.appA_hasActiveSeed : %s' % self.appA_hasActiveSeed)
            self.step.genInfo("self.appA_hasNewSeed : %s" % self.appA_hasNewSeed)
            self.step.genInfo("self.appA_detail : %s" % self.appA_detail)
        
            self.step.genInfo('self.appB_hasActiveSeed : %s' % self.appB_hasActiveSeed)
            self.step.genInfo("self.appB_hasNewSeed : %s" % self.appB_hasNewSeed)
            self.step.genInfo("self.appB_detail : %s" % self.appB_detail)        
        
            self.step.genInfo('self.appC_hasActiveSeed : %s' % self.appC_hasActiveSeed)
            self.step.genInfo("self.appC_hasNewSeed : %s" % self.appC_hasNewSeed)
            self.step.genInfo("self.appC_detail : %s" % self.appC_detail)    

            if self.appA_hasNewSeed == True and self.appB_hasNewSeed == True and self.appC_hasNewSeed == True \
            and self.appA_hasActiveSeed == True and self.appB_hasActiveSeed == True and self.appC_hasActiveSeed== True:
                self.step.genInfo(" Each appliance has new key. ")
                gotall = 1
                break
            else:
                self.step.genInfo("Loop number : %s" % y)
                time.sleep(5)
        if gotall == 0:
            raise AssertionError(" One or more appliance key is not active or no new key there. ")          
        






 

    def check_all_have_mac(self):
        self.mgmt0 = self.lan0 = self.lan1 = self.wan0 = self.wan1 = 0
        self.a1 = self.spsessions[0].execute("show interface mgmt0")
        self.a2 = self.a1.split("\n")
        self.step.genInfo(self.a2)
        self.step.genInfo(" ====================== ")
        self.a2 = self.a2[2::]
        for x in self.a2:
            self.step.genInfo(x)
            self.step.genInfo(" =================== ")
            self.m2 = re.search(r"HW address:\s+(.*)\r", x)
            if self.m2 != None:
                mgmt0_mac = self.m2.group(1)
        self.step.genInfo(mgmt0_mac)
        if mgmt0_mac == self.mgmt0Mac:
            self.step.genInfo(" mgmt0 has mac ")
            self.mgmt0 = 1
        
        time.sleep(20)
        self.a1 = self.spsessions[0].execute("show interface lan0")
        self.a2 = self.a1.split("\n")
        self.step.genInfo(self.a2)
        self.step.genInfo(" ====================== ")
        self.a2 = self.a2[2::]
        for x in self.a2:
            self.step.genInfo(x)
            self.step.genInfo(" =================== ")
            self.m2 = re.search(r"HW address:\s+(.*)\r", x)
            if self.m2 != None:
                lan0_mac = self.m2.group(1)
        self.step.genInfo(lan0_mac)
        if lan0_mac == self.lan0Mac:
            self.step.genInfo(" lan0 has mac ")
            self.lan0 = 1        
        
        
        time.sleep(20)
        self.a1 = self.spsessions[0].execute("show interface lan1")
        self.a2 = self.a1.split("\n")
        self.step.genInfo(self.a2)
        self.step.genInfo(" ====================== ")
        self.a2 = self.a2[2::]
        for x in self.a2:
            self.step.genInfo(x)
            self.step.genInfo(" =================== ")
            self.m2 = re.search(r"HW address:\s+(.*)\r", x)
            if self.m2 != None:
                lan1_mac = self.m2.group(1)
        self.step.genInfo(lan1_mac)
        if lan1_mac == self.lan1Mac:
            self.step.genInfo(" lan1 has mac ")
            self.lan1 = 1    


        time.sleep(20)
        self.a1 = self.spsessions[0].execute("show interface wan0")
        self.a2 = self.a1.split("\n")
        self.step.genInfo(self.a2)
        self.step.genInfo(" ====================== ")
        self.a2 = self.a2[2::]
        for x in self.a2:
            self.step.genInfo(x)
            self.step.genInfo(" =================== ")
            self.m2 = re.search(r"HW address:\s+(.*)\r", x)
            if self.m2 != None:
                wan0_mac = self.m2.group(1)
        self.step.genInfo(wan0_mac)
        if wan0_mac == self.wan0Mac:
            self.step.genInfo(" wan0 has mac ")
            self.wan0 = 1    


        time.sleep(20)    
        self.a1 = self.spsessions[0].execute("show interface wan1")
        self.a2 = self.a1.split("\n")
        self.step.genInfo(self.a2)
        self.step.genInfo(" ====================== ")
        self.a2 = self.a2[2::]
        for x in self.a2:
            self.step.genInfo(x)
            self.step.genInfo(" =================== ")
            self.m2 = re.search(r"HW address:\s+(.*)\r", x)
            if self.m2 != None:
                wan1_mac = self.m2.group(1)
        self.step.genInfo(wan1_mac)
        if wan1_mac == self.wan1Mac:
            self.step.genInfo(" wan1 has mac ")
            self.wan1 = 1            
        
        return self.mgmt0, self.lan0, self.lan1, self.wan0, self.wan1
