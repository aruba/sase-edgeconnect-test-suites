import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *
from testsuites.system.common.system_helpers import FlowsHelpers
import pprint
import pytz, datetime



pytestmark = [
    pytest.mark.keyrC02,
    pytest.mark.keyCGroup,
    pytest.mark.ipsec_key_rotation
]
class TestKeyRotate_c02_alarm_NewKey_Create_andClear(GmsKeyRotateTemp, unittest.TestCase):
    """
    GMS-21221: Key rotation 1 hour, after 30 minutes, should have New IPSec UDP Key Material alarm create, new key born, this alarm will be cleared.
    author: cindy chao
    """

    def init(self):
        pass

    def test_keyRotate_tc14_c02_alarm_NewKey_Create_andClear(self):
           
        self.step.genStep(" ***************************** ")
        self.step.genStep(" Config ipsec key one hour. ")
        self.step.genStep(" ***************************** ")
        self.enableKeyRotation() 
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
            raise AssertionError(" There should be a new KEY generated. But new key is not generated. ")        
        self.step.genStep(" Modify overlay wan port primary have MPLS1 and INET1. ")    
        self.modify_overlay()
        self.step.genStep(" Apply interface labels on appliances.")
        self.assignLabelOnInterface(0, "wan0", self.mpls1_id)   
        self.assignLabelOnInterface(0, "wan1", self.inet1_id)
        self.assignLabelOnInterface(1, "wan0", self.mpls1_id)
        self.assignLabelOnInterface(1, "wan1", self.inet1_id)
        self.assignLabelOnInterface(2, "wan0", self.mpls1_id)
        self.assignLabelOnInterface(2, "wan1", self.inet1_id)
        self.step.genInfo(" wait 60 seconds to push interface labels down to each appliance. ")
        time.sleep(180)
        
        self.step.genStep(" apply RealTime overlay to appliances. ")
        self.apply_BIO_to_3appliance(1)
        
        self.step.genStep(" Make sure all tunnels are up. ")
        self.check_appliance_tunnel(0) 
        self.check_appliance_tunnel(1)
        self.check_appliance_tunnel(2)
        
        '''
        gms_cli = {'mgmt_addr': self.gms_ip, 'login': 'root', 'password': self.gms_root_password}
        self.sess = session.Traffic_Generator(gms_cli)
        self.b1 = self.sess.execute('cd /home/gms/gms', timeout=60)
        self.step.genInfo(self.b1) 
        self.b1 = self.sess.execute('mysql.sh', timeout=60)
        self.step.genInfo(self.b1) 
        self.b1 = self.sess.execute('delete from appliancealarm;', timeout=60)
        self.step.genInfo(self.b1)  
        self.b1 = self.sess.execute('delete from gmsalarm;', timeout=60)
        self.step.genInfo(self.b1)
        self.b1 = self.sess.execute('close', timeout=60)
        self.step.genInfo(self.b1)  
        self.sess.close()             
        '''            
        
        self.step.genStep(" Active and new key are the same key. ")
        isworking = 0
        for x in range(60):
            time.sleep(10)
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
                
        if isworking == 0:
            raise AssertionError(" activeId_2 and newId_2 should not be the same. ")                  
             
        self.step.genStep(" Wait 20 minutes for New IPsec Key Material alarm. ")
        time.sleep(1200) 
               
        self.ecva = self.ecvb = self.ecvc = [] 
        self.ecva1 = self.ecvb1 = self.ecvc1 = []
        #self.a1 = getGmsRestSession(GmsRestURL.ALARM_GMS_ACTIVE)
        
        self.ecva_ne_id, self.ecvb_ne_id, self.ecvc_ne_id = self.appliance_ne_id()
        
        
        self.step.genStep(" In gms, get alarms for ecva, ecvb, ecvc. ")
        z = 0
        while z < 240:
            time.sleep(5)
            self.step.genInfo(" \n\n ")
            self.step.genInfo(" *********************************** ")
            self.step.genInfo(" Loop count number of getting alarms : %s " % z) 
            self.step.genInfo(" *********************************** ")
            self.getA = self.getB = self.getC = []
            self.idB = {
                    "ids": [
                        self.ecva_ne_id, self.ecvb_ne_id, self.ecvc_ne_id
                    ]
                }
            #self.a2 = postGmsRestSession(GmsRestURL.APPLIANCE_ALARM_VIEW_ALL_20, self.idB)
            #self.a2 = postGmsRestSession(GmsRestURL.APPLIANCE_ALARM_VIEW_ALL, self.idB)
            self.a2 = postGmsRestSession(GmsRestURL.APPLIANCE_ALARM_VIEW_ALL_10000, self.idB)
            self.step.genInfo(json.dumps(self.a2, indent=4))
            self.step.genInfo(" ========================================= ")
            for AB in self.a2:
                for key in AB:
                    if key == "applianceId":
                        if AB[key] == self.ecva_ne_id:
                            if (AB in self.getA):
                                self.step.genInfo(" Already Exist in List. ")
                            else: 
                                self.getA.append(AB)
            self.step.genInfo(json.dumps(self.getA, indent=4))
        
            self.step.genInfo(" ========================================= ")
        
            for AB in self.a2:
                for key in AB:
                    if key == "applianceId":
                        if AB[key] == self.ecvb_ne_id:
                            if (AB in self.getB):
                                self.step.genInfo(" Already Exist in List. ")
                            else: 
                                self.getB.append(AB)
            self.step.genInfo(json.dumps(self.getB, indent=4))                      
                  
            self.step.genInfo(" ========================================= ")
        
            for AB in self.a2:
                for key in AB:
                    if key == "applianceId":
                        if AB[key] == self.ecvc_ne_id:
                            if (AB in self.getC):
                                self.step.genInfo(" Already Exist in List. ")
                            else: 
                                self.getC.append(AB)
            self.step.genInfo(json.dumps(self.getC, indent=4))         
            
            
            if len(self.getA) != 0 and len(self.getB) != 0 and len(self.getC):
                self.step.genInfo(" Found New IPSec UDP Key Material alarm ")
                z = 300
                break
            else:
                self.step.genInfo(" One or more appliance can not find New IPsec UDP Key Material alarm. ")
            z = z + 1    
            
            
        if z != 300:
            raise AssertionError(" One or more appliance can not find New IPsec UDP Key Material alarm. ")
            
            
        ################################################
        self.step.genStep(" Check ecvb, ecvc have New IPSec UDP Key Material alarms. ")
        self.foundA = self.foundB = self.foundC = 0
        self.foundA1 = self.foundB1 = self.foundC1 = 0
        for newkey in self.getA:
            for key in newkey:
                if key == "description":
                    self.mA = re.search(r'New IPSec UDP Key Material will be activated at', newkey[key])
                    if self.mA != None:
                        self.foundA = 1
                if key == "clearBy":
                    self.mA1 = re.search(r"Orch : System", newkey[key])
                    if self.mA1 != None:
                        self.foundA1 = 1
            if self.foundA == 1 and self.foundA1 == 1:
                break                
            
        for newkey in self.getB:
            for key in newkey:
                if key == "description":
                    self.mB = re.search(r'New IPSec UDP Key Material will be activated at', newkey[key])
                    if self.mB != None:
                        self.foundB = 1
                if key == "clearBy":
                    self.mB1 = re.search(r"Orch : System", newkey[key])
                    if self.mB1 != None:
                        self.foundB1 = 1
            if self.foundB == 1 and self.foundB1 == 1:
                break            
                        
        for newkey in self.getC:
            for key in newkey:
                if key == "description":
                    self.mC = re.search(r'New IPSec UDP Key Material will be activated at', newkey[key])
                    if self.mC != None:
                        self.foundC = 1
                if key == "clearBy":
                    self.mC1 = re.search(r"Orch : System", newkey[key])
                    if self.mC1 != None:
                        self.foundC1 = 1
            if self.foundC == 1 and self.foundC1 == 1:
                break
                        
        if self.foundA == 1 and self.foundA1 == 1 and self.foundB == 1 and self.foundB1 ==1 and self.foundC == 1 and self.foundC1 ==1:
            self.step.genInfo(" New IPSec UDP Key Material will be activated at ALARM is created and cleared in all appliances. ")
        else:
            raise AssertionError(" New IPSec UDP Key Material will be activated at ALARM is created and cleared in all appliances. ")


        
 

        
