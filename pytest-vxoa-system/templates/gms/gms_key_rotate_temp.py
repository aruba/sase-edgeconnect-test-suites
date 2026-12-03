import lab_credentials
from api.common.apmgm_dependency import *
from api.common.cli_dependency import *
from api.common.gms_dependency import *
from testsuites.system.common.Flowlib import *
from testsuites.system.common.system_helpers import FlowsHelpers
from testsuites.system.common.OSPF_SP_lib import *
from testsuites.system.common.OSPF_VR_lib import *
from session import waitForAppliancesToReboot
import time
import re
import urllib.request, urllib.error, urllib.parse, json

class GmsKeyRotateTemp(FlowsHelpers, unittest.TestCase):
    """

    author: cindy chao
    """

    def setUp(self):
        self.step = StepGenerator(self.__class__.__doc__)
        self.drive_data = LoadDriveData.getDriveData(os.path.dirname(sys.modules[self.__class__.__module__].__file__)+"/drivedata.csv")
        self.acl_name = "AnyTraffic"
 
        #self.sp_name = ['ECVA', 'ECVB', 'ECVC', 'ECVD']
        self.sp_name = ['ECVA', 'ECVB', 'ECVC']
        self.sps = []
        for name in self.sp_name:
            sp_conf = ApMgmGlobals.getApplianceByIndex(name)
            self.sps.append(sp_conf)
        # pdb.set_trace()
        #self.step.genInfo(json.dumps(self.sps, indent=4))
        self.spsessions = [ApplianceSession(x) for x in self.sps]
        
        self.tb_params = ApMgmGlobals.getTestbed().testbed['parameters']
        self.sp1 = OSPF_SP_lib(self.spsessions[0], self.sps)
        self.sp2 = OSPF_SP_lib(self.spsessions[1], self.sps)
        self.sp3 = OSPF_SP_lib(self.spsessions[2], self.sps)
        #self.sp4 = OSPF_SP_lib(self.spsessions[3], self.sps)


        self.tb_params = ApMgmGlobals.getTestbed().testbed['parameters']
    
        self.gmsrest = GmsRest()
        self.fCli = FlowsCli()
        self.sp1_lan0 = self.tb_params['ecva-lan0-ip']
        self.step.genInfo("self.sp1_lan0 : %s " % self.sp1_lan0)
#        self.sp1_lan1 = self.tb_params['ecva-lan1-ip']
#        self.step.genInfo("self.sp1_lan1 : %s " % self.sp1_lan1)
        self.sp1_wan0 = self.tb_params['ecva-wan0-ip']
        self.step.genInfo("self.sp1_wan0 : %s " % self.sp1_wan0)
        self.sp1_wan1 = self.tb_params['ecva-wan1-ip']
        self.step.genInfo("self.sp1_wan1 : %s " % self.sp1_wan1)

        self.sp2_lan0 = self.tb_params['ecvb_lan0_ip']
#        self.sp2_lan1 = self.tb_params['ecvb-lan1-ip']
        self.sp2_wan0 = self.tb_params['ecvb-wan0-ip']
        self.sp2_wan1 = self.tb_params['ecvb-wan1-ip']

        self.sp3_lan0 = self.tb_params['ecvc-lan0-ip']
#        self.sp3_lan1 = self.tb_params['ecvc-lan1-ip']
        self.sp3_wan0 = self.tb_params['ecvc-wan0-ip']
        self.sp3_wan1 = self.tb_params['ecvc-wan1-ip']

        #self.sp4_lan0 = self.tb_params['ecvd-lan0-ip']
        #self.sp4_lan1 = self.tb_params['ecvd-lan1-ip']
        #self.sp4_wan0 = self.tb_params['ecvd-wan0-ip']
        #self.sp4_wan1 = self.tb_params['ecvd-wan1-ip']
        
#        self.vra1_g1 = self.tb_params['VRA1-g1']
#        self.vra2_g1 = self.tb_params['VRA2-g1']
#        self.vra3_g1 = self.tb_params['VRA3-g1']
#        self.vra4_g1 = self.tb_params['VRA4-g1']
        
        self.gms_ip = self.tb_params['gms_ip']
        self.gms_user = self.tb_params['gms_user']
        self.gms_password = self.tb_params['gms_password']
        self.gms_root_password = self.tb_params['gms_root_password']
        
        #self.vmware_host = self.tb_params['vm_host_ip']
        #self.vmware_host_user = self.tb_params['vmware_host_user']
        #self.vmware_host_password = self.tb_params['vmware_host_password']
        #self.step.genInfo("self.vmware_host : %s " % self.vmware_host)
        
        self.vmware_host = os.environ.get("VMWARE_HOST", (lab_credentials.get('ip_2995')))
        self.vmware_host_user = os.environ.get("VMWARE_HOST_USER", "root")
        self.vmware_host_password = os.environ.get("VMWARE_HOST_PASSWORD", "<set-vmware-host-password>")

        
        #self.mgmt0Mac = self.tb_params['ecva_mgmt0Mac']
        #self.step.genInfo("self.mgmt0Mac : %s " % self.mgmt0Mac)    
        #self.wan0Mac = self.tb_params['ecva_wan0Mac']
        #self.step.genInfo("self.wan0Mac : %s " % self.wan0Mac)
        #self.lan0Mac = self.tb_params['ecva_lan0Mac']
        #self.step.genInfo("self.wan0Mac : %s " % self.lan0Mac)
        #self.wan1Mac = self.tb_params['ecva_wan1Mac']
        #self.step.genInfo("self.wan1Mac : %s " % self.wan1Mac)
        #self.lan1Mac = self.tb_params['ecva_lan1Mac']
        #self.step.genInfo("self.lan1Mac : %s " % self.lan1Mac)
        
        self.ecva_mgmt0 = self.tb_params['ecva_mgmt0']
        self.ecvb_mgmt0 = self.tb_params['ecvb_mgmt0']
        self.ecvc_mgmt0 = self.tb_params['ecvc_mgmt0']


              
        self.mpls1_id = self.getGMS_intf_label_id("MPLS1")
        self.inet1_id = self.getGMS_intf_label_id("INET1")
        self.inet2_id = self.getGMS_intf_label_id("INET2")
        self.lte_id = self.getGMS_intf_label_id("LTE")            
               

        self.bios = self.gmsrest.getOverlays()
        #self.step.genInfo(json.dumps(self.bios, indent=4))
        
        vm_host_name = self.tb_params['vm_host_name']
        self.step.genInfo(" vm_host_name : %s " % vm_host_name)
        #vm_host_name = "ccospf-ecva"
        #self.vmware_sess = session.Traffic_Generator({'mgmt_addr': self.vmware_host, 'login': self.vmware_host_user, 'password': self.vmware_host_password})
        #self.output = self.vmware_sess.execute("vim-cmd vmsvc/getallvms | grep %s" % vm_host_name)
        #self.step.genInfo(json.dumps(self.output, indent=4))
        #self.ecva_vid = self.output.splitlines()[-1].split()[0]
        #self.step.genInfo("VM ecva guest id is %s" % self.ecva_vid)
        #self.step.genInfo(" ====================================== ")
        
        #self.gms_vm_name = self.tb_params['gms_vm_name']
        #self.step.genInfo(" self.gms_vm_name : %s " % self.gms_vm_name)
        #self.output = self.vmware_sess.execute("vim-cmd vmsvc/getallvms | grep %s" % self.gms_vm_name)
        #self.step.genInfo(json.dumps(self.output, indent=4))
        #self.gms_vid = self.output.splitlines()[-1].split()[0]
        #self.step.genInfo("VM gms guest id is %s" % self.gms_vid)
        
        
        #self.account = self.tb_params['portal_account']
        
        
        
        # Login Tg Linux
        #self.tgs_name = ['tga3-fc28']
        #self.tgs = createSpecificTgInfos(self.tgs_name, 'full')
        #self.tgs[0]['tgsess'].execute("ls" )
        
        

        self.init()
        #self.connectGms()
        spa_cmd = ["system auto-subnet add-local-wan enable",
                   "system auto-subnet add-local-lan enable"]
        list([self.spsessions[0].execute(x) for x in spa_cmd])
        spb_cmd = ["system auto-subnet add-local-wan enable",
                   "system auto-subnet add-local-lan enable"]
        list([self.spsessions[1].execute(x) for x in spb_cmd])
        spc_cmd = ["system auto-subnet add-local-wan enable",
                   "system auto-subnet add-local-lan enable"]
        list([self.spsessions[2].execute(x) for x in spa_cmd])
        spd_cmd = ["system auto-subnet add-local-wan enable",
                   "system auto-subnet add-local-lan enable"]
        #map(lambda x: self.spsessions[3].execute(x), spb_cmd)        
        #self.beyond8210 = compareApplianceVersion(self.spsessions[0], "<redacted-ip>")

        self.acl_name = "anything"
        self.step.genStep("Add acl on all appliances.")
        for spsession in self.spsessions:
            spsession.execute('no access-list %s 10' % self.acl_name)
            spsession.execute("access-list %s 10 permit matchstr any" % self.acl_name)

        self.a1 = getGmsRestSession(GmsRestURL.GMS_OVERLAYS_CONFIG)
        for x in self.a1:
            for key in x:
                if key == "name":
                    if x[key] == "RealTime":
                        self.a2 = x
                    
        for key in self.a2:
            if key == "id":
                self.RTID = self.a2[key]
        self.step.genInfo(" RealTime ID: %s" % self.RTID)    


    def connectGms(self):
        # Config ospfreg-ecva connect with GMS
        gms_json = {
            (lab_credentials.get('ip_0505')): {
                "self": (lab_credentials.get('ip_0505')),
                "ssl_enabled": True,
                "keepalive_count": 1,
                "port": 443
            }
        }
        for session in self.sps:
            ret=appliancePostBySp(RestURL.GMS_REACHABILITY, gms_json, session)
            self.step.genInfo(ret)
        #ret = appliancePost(RestURL.GMS_REACHABILITY, gms_json)

    def getKeyRotationFromScheduledJob(self):
        self.ikeR= getGmsRestSession((GmsRestURL.SCHEDULEDJOBS2) % 7)
        self.step.genInfo("  Get the key rotation information.")
        self.step.genInfo(json.dumps(self.ikeR, indent=4)) 
        for key in self.ikeR:
            if key == "enabled":
                self.KeyRotateEnable = self.ikeR[key]  
            if key == "currentlyRunning":
                self.currentRunning = self.ikeR[key]
            if key == "runNow":
                self.runNow = self.ikeR[key]
            if key == "schedule":
                self.schedule = self.ikeR[key]            
        return self.KeyRotateEnable, self.currentRunning, self.runNow, self.schedule       


    def getKeyRotateStatus(self):
        a1 = True    
        self.ikeStatus= getGmsRestSession((GmsRestURL.SCHEDULEDJOBS2) % 7)
        self.step.genInfo("  Get the key rotation information.")
        self.step.genInfo(json.dumps(self.ikeStatus, indent=4))    
        
        for x in self.ikeStatus:
            for key in x:
                if key == "jobCategory":
                    self.step.genInfo(" value of jobCategory : %s " % x["jobCategory"])
                    if x["jobCategory"] == 7:
                        self.getIndex = self.ikeStatus.index(x)
                        self.step.genInfo(" Index number: %s " % self.getIndex)
                        self.theOne = self.ikeStatus[self.getIndex]
                        break                
        self.step.genInfo(" ================== ")
        self.step.genInfo(json.dumps(self.theOne, indent=4))
        self.step.genInfo(" ================== ")
        for key in self.theOne:
            if key == "enabled":
                if self.theOne["enabled"] == True:   
                    return a1
                else:
                    a1 = False          
                    return a1                        

    def enableKeyRotation(self):
        self.step.genInfo("\n")
        self.step.genStep(" Enable key rotation.")
        self.a = {"persistSeed": True, "seedLifeTimeDuration": 0,
             "maxActivationWaitTime": "null",
             "scheduleConfig": {
                 "enabled": True,
                 "schedule": {"recurrence": {"hourly": 1},
                 "effectiveTime": 1596406740}
             }
            }     
    
        self.A1 = postGmsRestSession(GmsRestURL.IKELESSCONFIG, self.a)


    def enableKeyRotation_3hours(self):
        self.step.genInfo("\n")
        self.step.genStep(" Enable key rotation.")
        self.a = {"persistSeed": True, "seedLifeTimeDuration": 0,
             "maxActivationWaitTime": 9000,
             "scheduleConfig": {
                 "enabled": True,
                 "schedule": {"recurrence": {"hourly": 3},
                 "effectiveTime": 1596406740}
             }
            }     
    
        self.A1 = postGmsRestSession(GmsRestURL.IKELESSCONFIG, self.a)


    def disableKeyRotation(self):
        self.step.genInfo("\n")
        self.step.genStep(" Disable key rotation.")
        self.a = {"persistSeed": True, "seedLifeTimeDuration": 0,
             "maxActivationWaitTime": "null",
             "scheduleConfig": {
                 "enabled": False,
                 "schedule": {"recurrence": {"hourly": 1},
                 "effectiveTime": 1596406740}
             }
            } 
        postGmsRestSession(GmsRestURL.IKELESSCONFIG, self.a)    
    
    #########################################
        
    def deleteLabelOnInterface(self, spnum, intf):
        #get deployment, change the interface label to empty string of the interface of the appliance.
        self.intf = intf
        self.intflabel = ""
        self.A1 = applianceGetBySp(RestURL.DEPLOYMENT, self.sps[spnum])
        self.step.genInfo(json.dumps(self.A1, indent=4))
        
        for key in list(self.A1.keys()):
            #self.step.genInfo(key)           
            if key == "modeIfs":
                self.lst10 = self.A1["modeIfs"]
                break

        for x in self.lst10:
            if x["ifName"] == intf:
                self.lst20 = x
        
        for k in list(self.lst20.keys()):
            self.step.genInfo(k)
            if k == "applianceIPs":
                self.lst30 = self.lst20["applianceIPs"]
                
        for z in list(self.lst30[0].keys()):
            if z == "label":
                self.step.genInfo("Found the key. ")
                self.lst30[0]["label"] = ""
        
        appliancePostBySp(RestURL.DEPLOYMENT, self.A1, self.sps[spnum])        
        
    def assignLabelOnInterface(self, spnum, intf, labelID):
        #get deployment, change the interface label value of the interface of the appliance.
        self.intf = intf
        self.intflabel = ""
        self.A1 = applianceGetBySp(RestURL.DEPLOYMENT, self.sps[spnum])
        self.step.genInfo(json.dumps(self.A1, indent=4))
        
        for key in list(self.A1.keys()):
            #self.step.genInfo(key)           
            if key == "modeIfs":
                self.lst10 = self.A1["modeIfs"]
                break

        for x in self.lst10:
            if x["ifName"] == intf:
                self.lst20 = x
        
        for k in list(self.lst20.keys()):
            self.step.genInfo(k)
            if k == "applianceIPs":
                self.lst30 = self.lst20["applianceIPs"]
                
        for z in list(self.lst30[0].keys()):
            if z == "label":
                self.step.genInfo("Found the key. assignLabelOnInterface  ")
                self.lst30[0]["label"] = labelID
        
        appliancePostBySp(RestURL.DEPLOYMENT, self.A1, self.sps[spnum])
                
        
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

    def get_appliance_intf_label_status(self, spnum, intf):
        #given spnumber, given interface, see the interface has label assign or not
        #no assign, return empty, assigned, return the interface id.
        self.intf = intf
        self.intflabel = ""
        self.A1 = applianceGetBySp(RestURL.DEPLOYMENT, self.sps[spnum])
        self.step.genInfo(json.dumps(self.A1, indent=4))
        for key in list(self.A1.keys()):
            self.step.genInfo(key)
            
            if key == "modeIfs":
                self.lst10 = self.A1["modeIfs"]
                break
        #self.step.genInfo(" Following is self.lst10 ")
        #self.step.genInfo(self.lst10)
        #self.step.genInfo("       self.lst10        ")
        #self.step.genInfo(" \n\n ")
        for x in self.lst10:
            if x["ifName"] == intf:
                self.lst20 = x
        
        #self.step.genInfo(" Following is self.lst20 ")
        #self.step.genInfo(self.lst20)
        #self.step.genInfo("       self.lst20        ")
        #self.step.genInfo(" \n\n ")
        for k in list(self.lst20.keys()):
            self.step.genInfo(k)
            if k == "applianceIPs":
                self.lst30 = self.lst20["applianceIPs"]
                
        #self.step.genInfo(" Following is self.lst30 ")
        #self.step.genInfo(json.dumps(self.lst30, indent=4))
        #self.step.genInfo("       self.lst30        ")                
        #self.step.genInfo(" \n\n ")

        for z in list(self.lst30[0].keys()):
            if z == "label":
                self.step.genInfo("Found the key. ")
                self.found = self.lst30[0]["label"]

        self.step.genInfo("The %s intf label: %s" % (self.intf, self.found))
        return self.found

    #########################################
    
    def get_Tunnel_Id(self, spnum):
        self.a1 = self.spsessions[spnum].execute("show tunnel summary")       
        pattern2 = re.compile(r'tunnel_\d+')
        self.p2 = pattern2.findall(self.a1)
        self.step.genInfo(json.dumps(self.p2, indent=4))    
        return self.p2
        #self.tunnels = applianceGet(RestURL.TUNNELS_ID % self.p2[-1], other_app='no')
        #self.step.genInfo(json.dumps(self.tunnels, indent=4))
        #for key in self.tunnels:
        #    if key == "admin":
        #        self.tunnels[key] = "down"
        #appliancePost(RestURL.TUNNELS_ID % self.p2[-1], self.tunnels, other_app='no')
        
    def A_adminDown_Tunnel(self, downT):
        self.tunnels = applianceGet(RestURL.TUNNELS_ID % downT, other_app='no')
        self.step.genInfo(json.dumps(self.tunnels, indent=4))
        for key in self.tunnels:
            if key == "admin":
                self.tunnels[key] = "down"
        appliancePost(RestURL.TUNNELS_ID % downT, self.tunnels, other_app='no')


    def A_adminUP_Tunnel(self, upT):
        self.tunnels = applianceGet(RestURL.TUNNELS_ID % upT, other_app='no')
        self.step.genInfo(json.dumps(self.tunnels, indent=4))
        for key in self.tunnels:
            if key == "admin":
                self.tunnels[key] = "up"
        appliancePost(RestURL.TUNNELS_ID % upT, self.tunnels, other_app='no')

    
    def check_appliance_tunnel(self, spnum):   
        #applianceCliToShell(self.spsessions[spnum])
        #self.b = self.spsessions[spnum].execute("sc show version", timeout=60)
        #self.step.genInfo(self.b)
        
        self.flag1 = self.flag2 = 0
        x = 0
        while x <= 10:
            time.sleep(10)
            self.a1 = self.spsessions[spnum].execute("show tunnel summary")
            self.step.genInfo(self.a1)
            pattern1 = re.compile(r'bondedTunnel_*')
            self.p1 = pattern1.findall(self.a1)
            pattern2 = re.compile(r'tunnel_\d+')
            self.p2 = pattern2.findall(self.a1)
            if len(self.p1) == 2 and len(self.p2) == 4:
                self.flag1 = 1
                break
            x = x+1
        #if x > 10:
        #    raise AssertionError(" Tunnels are not all up. ")   
        x = 0
        while x <= 120:
            time.sleep(5)
            self.a1 = self.spsessions[spnum].execute("show tunnel summary")
            pattern3 = re.compile(r'Down')
            self.p3 = pattern3.findall(self.a1)            
            if len(self.p3) != 0:
                x = x + 1
            else:
                self.flag2 = 1
                break
        if self.flag1 == 1 and self.flag2 == 1:
            self.step.genInfo(" Overlays and Tunnels are all UP. ")
        else:
            raise AssertionError(" One or more overlays or tunnels are down. ")
        

    def check_appliance_tunnel_nowait(self, spnum):   
        #applianceCliToShell(self.spsessions[spnum])
        #self.b = self.spsessions[spnum].execute("sc show version", timeout=60)
        #self.step.genInfo(self.b)
        
        x = 0
        while x <= 10:
            self.a1 = self.spsessions[spnum].execute("show tunnel summary")
            self.step.genInfo(self.a1)
            pattern1 = re.compile(r'bondedTunnel_*')
            self.p1 = pattern1.findall(self.a1)
            pattern2 = re.compile(r'tunnel_\d+')
            self.p2 = pattern2.findall(self.a1)
            if len(self.p1) == 2 and len(self.p2) == 4:
                break
            x = x+1
        if x > 10:
            raise AssertionError(" Tunnels are not all up. ") 



            
        
    #########################################
    def create_Overlay(self):   

        self.data1 = {
                "name": self.ol,
                "topology": {
                  "topologyType": 1,
                  "hubs": [],
                  "useRegions": False,
                  "externalHubs": []
                },
                "match": {
                  "acl": "anything"
                },
                "brownoutThresholds": {
                  "loss": 0,
                  "latency": 0,
                  "jitter": 0
                },
                "wanPorts": {
                  "primary": [self.mpls1_id, self.inet1_id],
                  "secondary": [],
                  "backup": [
                    "3",
                    "6"
                  ],
                  "multiCrossConnect": {}
                },
                "bondingPolicy": 1,
                "useBackupOnBrownout": False,
                "pathLoading": 3,
                "minFecPercentage": 100,
                "maxFecPercentage": 100,
                "disqualifyBehavior": 1,
                "linkReorderFrequency": 2,
                "minPOCWait": 0,
                "maxPOCWait": 100,
                "fecWaitTime": 2,
                "useSecondaryOnBrownout": False,
                "wanLabelMap": {
                  "1": {
                    "priority": 0,
                    "cost": 0,
                    "boundaryBehavior": 1
                  },
                  "2": {
                    "priority": 0,
                    "cost": 0,
                    "boundaryBehavior": 1
                  },
                  "3": {
                    "priority": 2,
                    "cost": 0,
                    "boundaryBehavior": 2
                  },
                  "6": {
                    "priority": 2,
                    "cost": 0,
                    "boundaryBehavior": 2
                  }
                },
                "trafficClass": "1",
                "tunnelUsagePolicy": {
                  "1": {
                    "condition": 1,
                    "links": [
                      "1-1",
                      "2-2"
                    ]
                  },
                  "2": {
                    "condition": 2,
                    "links": [
                      "1-1",
                      "2-2"
                    ]
                  },
                  "3": {
                    "condition": 1,
                    "links": [
                      "3-3",
                      "6-6"
                    ]
                  },
                  "4": {
                    "condition": 2,
                    "links": [
                      "3-3",
                      "6-6"
                    ]
                  }
                },
                "boostTraffic": False,
                "overlayFallbackOption": "1",
                "lanDscp": "trust-lan",
                "wanDscp": "trust-lan",
                "internetPolicy": {
                  "policyList": [
                    "local_breakout",
                    "backhaul_via_overlay"
                  ],
                  "localBreakout": {
                    "primary": [
                      "6",
                      "2"
                    ],
                    "backup": [
                      "3"
                    ]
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
  
          
        self.olId = postGmsRestSession(GmsRestURL.GMS_OVERLAYS_CONFIG, self.data1)
        self.step.genInfo(" self.olId : %s" % self.olId)
    #########################################
    def modify_overlay(self):
    
        self.D1 = getGmsRestSession(GmsRestURL.GMS_OVERLAYS_CONFIG_ID % self.RTID)
        #putGmsRestSession(GmsRestURL.GMS_OVERLAYS_CONFIG_ID % self.RTID, self.D1)
        for key in self.D1:
            if key == "match":
                self.D1[key] = {"acl": "anything"}
        
        for key in self.D1:
            if key == "id":
                self.olId = self.D1[key]
                self.step.genInfo("RealTime ID : %s " % self.olId)
            if key == "wanPorts":
                gotWan = self.D1[key]
                
        for key in gotWan:
            if key == "primary":
                gotWan[key] = [self.mpls1_id, self.inet1_id]
                
        for key in gotWan:
            #if key == "id":
            #    self.olId = self.D1[key]
            #    self.step.genInfo("RealTime ID : %s " % self.olId)
            if key == "multiCrossConnect":
                gotMultiCross = gotWan[key]   
        
        #self.step.genInfo(" ********************************* ")
        #self.step.genInfo(gotMultiCross)
        #self.step.genInfo(" ********************************* ")
        for key in gotMultiCross:
            if key == "Group1":   
                gotMultiCross[key] = []            
        #self.step.genInfo(" ********************************* ")
        #self.step.genInfo(gotMultiCross)
        #self.step.genInfo(" ********************************* ")        
        
        self.step.genInfo(" ==================================================== \n")
        self.step.genInfo(json.dumps(self.D1, indent=4))      
        
        putGmsRestSession(GmsRestURL.GMS_OVERLAYS_CONFIG_ID % self.RTID, self.D1)
        
        
    #########################################
    def get_ikeless_status(self):
        self.ecva_ne_id, self.ecvb_ne_id, self.ecvc_ne_id = self.appliance_ne_id()
        self.ikelessS = getGmsRestSession(GmsRestURL.IKELESSSEEDSTATUS)
        self.step.genInfo(json.dumps(self.ikelessS, indent=4))
        for key in self.ikelessS:
            if key == self.ecva_ne_id:
                appA = self.ikelessS[key]
            if key == self.ecvb_ne_id:
                appB = self.ikelessS[key]
            if key == self.ecvc_ne_id:
                appC = self.ikelessS[key]
        for key in appA:
            if key == "hasActiveSeed":
                self.appA_hasActiveSeed = appA[key]
            if key == "hasNewSeed":
                self.appA_hasNewSeed = appA[key]
            if key == "detail":
                self.appA_detail = appA[key]
        for key in appB:
            if key == "hasActiveSeed":
                self.appB_hasActiveSeed = appB[key]
            if key == "hasNewSeed":
                self.appB_hasNewSeed = appB[key]
            if key == "detail":
                self.appB_detail = appB[key]        
        for key in appC:
            if key == "hasActiveSeed":
                self.appC_hasActiveSeed = appC[key]
            if key == "hasNewSeed":
                self.appC_hasNewSeed = appC[key]
            if key == "detail":
                self.appC_detail = appC[key]         
        
        return self.appA_hasActiveSeed, self.appA_hasNewSeed, self.appA_detail, self.appB_hasActiveSeed, self.appB_hasNewSeed, self.appB_detail, self.appC_hasActiveSeed, self.appC_hasNewSeed, self.appC_detail
        
        
        
        
        
    #########################################
    def rebootAppliance(self, sp=0, waitTime=90):
        self.step.genStep('Reboot appliance: %s' % self.sp_name[sp])
        self.spsessions[sp].execute('wr m', timeout=60)
        time.sleep(15)
        for num in range(1, 21):
            self.step.genStep("Retry the %d/20 times to reboot appliance in every 30 seconds" % num)
            try:
                ret = self.spsessions[sp].execute('reboot', timeout=60)
                if 'Request failed' not in ret:
                    self.step.genWarning("System shutdown initiated -- logging off.")
                    self.spsessions[sp].execute('exit')
                    self.spsessions[sp].execute('exit')
                    self.spsessions[sp].execute('exit')
                    break
                else:
                    time.sleep(30)
            except Exception as e:
                self.step.genWarning("System shutdown initiated ... This will take a few minutes ... reboot")
                break
        #session.waitForAppliancesToReboot([self.spsessions[sp]], final_wait=240)
        session.waitForAppliancesToReboot([self.spsessions[sp]], final_wait=waitTime)
        self.step.genStep("Regain appliance [%s] session" % self.sp_name[sp])
        
        #self.spsessions[0].close()
        #self.spsessions[0] = ApplianceSession(self.sps[0])
        #out2 = self.spsessions[0].execute('show version')
        #self.step.genInfo(out2)
        #return self.spsessions[0]        
        
        self.spsessions[sp].close()
        self.spsessions[sp] = ApplianceSession(self.sps[sp])
        self.a = self.spsessions[sp].execute('show version')
        self.step.genInfo(self.a)        
        return self.spsessions[sp]

    #########################################
    def rebootApplianceLoop(self, spN=0, waitTime=90, LoopN=10):
        self.step.genStep('Reboot appliance: %s' % self.sp_name[spN])
        self.spsessions[spN].execute('wr m', timeout=60)
        time.sleep(15)
        for a1 in range(LoopN):
            for num in range(1, 21):
                self.step.genStep("Retry the %d/20 times to reboot appliance in every 30 seconds" % num)
                try:
                    ret = self.spsessions[spN].execute('reboot', timeout=60)
                    if 'Request failed' not in ret:
                        self.step.genWarning("System shutdown initiated -- logging off.")
                        self.spsessions[spN].execute('exit')
                        self.spsessions[spN].execute('exit')
                        self.spsessions[spN].execute('exit')
                        break
                    else:
                        #self.step.genInfo(" Now it is spleeping 30 seconds. ")
                        #time.sleep(30) 
                        pass                        
                except Exception as e:
                    self.step.genWarning("System shutdown initiated ... This will take a few minutes ... reboot")
                    break
            session.waitForAppliancesToReboot([self.spsessions[spN]], final_wait=waitTime)
            self.step.genStep("Regain appliance [%s] session" % self.sp_name[spN])
            self.spsessions[spN].close()
            self.spsessions[spN] = ApplianceSession(self.sps[spN])
            self.a = self.spsessions[spN].execute('show version')
            self.step.genInfo(self.a)     


    #########################################  
    
    def get3ApplianceNE_ID(self):
        ecva_mgmt0 = self.tb_params['ecva_mgmt0']
        ecvb_mgmt0 = self.tb_params['ecvb_mgmt0']
        ecvc_mgmt0 = self.tb_params['ecvc_mgmt0']
        return ecva_mgmt0, ecvb_mgmt0, ecvc_mgmt0
    
    
    
    def apply_BIO_to_3appliance(self, oId=1):
        self.ecva_ne_id, self.ecvb_ne_id, self.ecvc_ne_id = self.appliance_ne_id()
        '''
        ecva_mgmt0, ecvb_mgmt0, ecvc_mgmt0 = self.get3ApplianceNE_ID()
        apps = getGmsRestSession(GmsRestURL.APPLIANCE)
        self.step.genInfo(json.dumps(apps, indent=4))
        for a in apps:
            for key in a:
                if key == "ip":
                    if a[key] == ecva_mgmt0:
                        app_a = a
                    elif a[key] == ecvb_mgmt0:
                        app_b = a
                    elif a[key] == ecvc_mgmt0:
                        app_c = a  
        for key in app_a:
            if key == "serial":
                app_a_serial = app_a[key]
        for key in app_b:
            if key == "serial":
                app_b_serial = app_b[key]
        for key in app_c:
            if key == "serial":
                app_c_serial = app_c[key]
                
        ecva_ne_id = filter(lambda x: x["serial"] == app_a_serial, apps)[0]["id"]    
        ecvb_ne_id = filter(lambda x: x["serial"] == app_b_serial, apps)[0]["id"]      
        ecvc_ne_id = filter(lambda x: x["serial"] == app_c_serial, apps)[0]["id"]   

        self.step.genInfo(" ecva_ne_id : %s " % ecva_ne_id)
        self.step.genInfo(" ecvb_ne_id : %s " % ecvb_ne_id)
        self.step.genInfo(" ecvc_ne_id : %s " % ecvc_ne_id)
        '''
        
        self.a1 = {
          oId: [
            self.ecva_ne_id,
            self.ecvb_ne_id,
            self.ecvc_ne_id
          ]
          #"2": [],
          #"3": [],
          #"4": []
        } 
               
        postGmsRestSession(GmsRestURL.GMS_OVERLAYS_ASSOCIATION, self.a1)
        
        
    def remove_BIO_to_3appliance_All(self, oId=1):
        self.ecva_ne_id, self.ecvb_ne_id, self.ecvc_ne_id = self.appliance_ne_id()
        '''
        ecva_mgmt0, ecvb_mgmt0, ecvc_mgmt0 = self.get3ApplianceNE_ID()
        apps = getGmsRestSession(GmsRestURL.APPLIANCE)
        self.step.genInfo(json.dumps(apps, indent=4))
        for a in apps:
            for key in a:
                if key == "ip":
                    if a[key] == ecva_mgmt0:
                        app_a = a
                    elif a[key] == ecvb_mgmt0:
                        app_b = a
                    elif a[key] == ecvc_mgmt0:
                        app_c = a  
        for key in app_a:
            if key == "serial":
                app_a_serial = app_a[key]
        for key in app_b:
            if key == "serial":
                app_b_serial = app_b[key]
        for key in app_c:
            if key == "serial":
                app_c_serial = app_c[key]
                
        ecva_ne_id = filter(lambda x: x["serial"] == app_a_serial, apps)[0]["id"]    
        ecvb_ne_id = filter(lambda x: x["serial"] == app_b_serial, apps)[0]["id"]      
        ecvc_ne_id = filter(lambda x: x["serial"] == app_c_serial, apps)[0]["id"]   

        self.step.genInfo(" ecva_ne_id : %s " % ecva_ne_id)
        self.step.genInfo(" ecvb_ne_id : %s " % ecvb_ne_id)
        self.step.genInfo(" ecvc_ne_id : %s " % ecvc_ne_id)    
   
        #ecva_ne_id_1 = "%s" % ecva_ne_id
        #self.a1 = {
        #  "%s" % ecva_ne_id: [],
        #  "%s" % ecvb_ne_id: [],
        #  "%s" % ecvc_ne_id: []          
        #}

        #self.a1 = {
        #  "0.NE": [],
        #  "1.NE": [],
        #  "2.NE": []
        #}
        '''
        deleteGmsRestSession(GmsRestURL.GMS_OVERLAYS_ASSOCIATION_ID_NEPK % (oId, self.ecva_ne_id))
        deleteGmsRestSession(GmsRestURL.GMS_OVERLAYS_ASSOCIATION_ID_NEPK % (oId, self.ecvb_ne_id))
        deleteGmsRestSession(GmsRestURL.GMS_OVERLAYS_ASSOCIATION_ID_NEPK % (oId, self.ecvc_ne_id))
        #postGmsRestSession(GmsRestURL.GMS_OVERLAYS_REMOVE, self.a1)
    
        
    def appliance_ne_id(self):
        #ecva_mgmt0, ecvb_mgmt0, ecvc_mgmt0 = self.get3ApplianceNE_ID()
        self.ecva_serial, self.ecvb_serial, self.ecvc_serial = self.appliance_serial_numbers_1()
        self.step.genInfo("self.ecva_serial : %s" % self.ecva_serial)
        self.step.genInfo("self.ecvb_serial : %s" % self.ecvb_serial)
        self.step.genInfo("self.ecvc_serial : %s" % self.ecvc_serial)
        
        apps = getGmsRestSession(GmsRestURL.APPLIANCE)
        self.step.genInfo(json.dumps(apps, indent=4))
        
        self.ecva_ne_id = [x for x in apps if x["serial"] == self.ecva_serial][0]["id"]
        self.step.genInfo(" self.ecva_ne_id : %s " % self.ecva_ne_id)
        
        self.ecvb_ne_id = [x for x in apps if x["serial"] == self.ecvb_serial][0]["id"]
        self.step.genInfo(" self.ecvb_ne_id : %s " % self.ecvb_ne_id)
        
        self.ecvc_ne_id = [x for x in apps if x["serial"] == self.ecvc_serial][0]["id"]
        self.step.genInfo(" self.ecvc_ne_id : %s " % self.ecvc_ne_id)
        
 
        return self.ecva_ne_id, self.ecvb_ne_id, self.ecvc_ne_id         
        

    def appliance_serial_numbers_1(self):
        self.ecva_serial_1 = "00-1B-BC-09-B5-AA"
        self.ecvaSys = self.spsessions[0].execute('show system')
        self.m1 = re.search(r"System Serial No.:\s+(.*)\r", self.ecvaSys)
        if self.m1 != None:
            self.ecva_serial = self.m1.group(1)
            self.step.genInfo("self.ecva_serial : %s" % self.ecva_serial)
            if self.ecva_serial == self.ecva_serial_1:
                self.step.genInfo(" They are the same. ")
            
        
        self.ecvbSys = self.spsessions[1].execute('show system')
        self.m1 = re.search(r"System Serial No.:\s+(.*)\r", self.ecvbSys)
        if self.m1 != None:
            self.ecvb_serial = self.m1.group(1)
            self.step.genInfo("self.ecvb_serial : %s" % self.ecvb_serial)
            

        self.ecvcSys = self.spsessions[2].execute('show system')
        self.m1 = re.search(r"System Serial No.:\s+(.*)\r", self.ecvcSys)
        if self.m1 != None:
            self.ecvc_serial = self.m1.group(1)
            self.step.genInfo("self.ecvc_serial : %s" % self.ecvc_serial)                
                
        
        return self.ecva_serial, self.ecvb_serial, self.ecvc_serial        









    def appliance_serial_numbers(self):
        ecva_mgmt0, ecvb_mgmt0, ecvc_mgmt0 = self.get3ApplianceNE_ID()
        apps = getGmsRestSession(GmsRestURL.APPLIANCE)
        self.step.genInfo(json.dumps(apps, indent=4))
        for a in apps:
            for key in a:
                if key == "ip":
                    if a[key] == ecva_mgmt0:
                        app_a = a
                    elif a[key] == ecvb_mgmt0:
                        app_b = a
                    elif a[key] == ecvc_mgmt0:
                        app_c = a  
                  
        for key in app_a:
            if key == "serial":
                app_a_serial = app_a[key]
        for key in app_b:
            if key == "serial":
                app_b_serial = app_b[key]
        for key in app_c:
            if key == "serial":
                app_c_serial = app_c[key]
                
        self.ecva_serial = [x for x in apps if x["serial"] == app_a_serial][0]["serial"]    
        self.ecvb_serial = [x for x in apps if x["serial"] == app_b_serial][0]["serial"]      
        self.ecvc_serial = [x for x in apps if x["serial"] == app_c_serial][0]["serial"]   

        self.step.genInfo(" self.ecva_serial : %s " % self.ecva_serial)
        self.step.genInfo(" self.ecvb_serial : %s " % self.ecvb_serial)
        self.step.genInfo(" self.ecvc_serial : %s " % self.ecvc_serial)    
        return self.ecva_serial, self.ecvb_serial, self.ecvc_serial        

    
        
    def update_BIO_1(self, overId, topologyId, intfid1, intfid2, intfid3):
        self.mpls2_id = self.get_interface_labelsId_GMS("MPLS2")
        self.mpls1_id = self.get_interface_labelsId_GMS("MPLS1")
        self.inet1_id = self.get_interface_labelsId_GMS("INET1")
        self.inet2_id = self.get_interface_labelsId_GMS("INET2")
        self.lte_id = self.get_interface_labelsId_GMS("LTE")
        #self.wan1_id = self.get_interface_labelsId_GMS("WAN1")
        #self.wan2_id = self.get_interface_labelsId_GMS("WAN2")
        #self.wan3_id = self.get_interface_labelsId_GMS("WAN3")
        #self.wan4_id = self.get_interface_labelsId_GMS("WAN4")    
        self.id1 = overId
        self.topologyId = topologyId
        self.intfid1 = intfid1
        self.intfid2 = intfid2
        self.intfid3 = intfid3
        data3 = {
            "%s" % self.id1: {
                "0": {
                    "name": "A3",
                    "id": self.id1,
                    "topology": {
                        "topologyType": self.topologyId,
                        "hubs": [],
                        "useRegions": False,
                        "externalHubs": []
                    },
                    "match": {
                        "acl": "AnyTraffic"
                    },
                    "brownoutThresholds": {
                    "loss": 0,
                    "latency": 0,
                    "jitter": 0
                    },
                    "wanPorts": {
                        "primary": [
                            self.intfid1,
                            self.intfid2,
                            self.intfid3
                        ],
                        "backup": [],
                        "multiCrossConnect": {}
                    },
                    "bondingPolicy": 2,
                    "useBackupOnBrownout": False,
                    "trafficClass": "1",
                    "tunnelUsagePolicy": {
                    "1": {
                        "condition": 1,
                        "links": [
                            "%s-%s" % (self.intfid1, self.intfid1),
                            "%s-%s" % (self.intfid2, self.intfid2),
                            "%s-%s" % (self.intfid3, self.intfid3)
                        ]
                    },
                    "2": {
                        "condition": 2,
                        "links": [
                            "%s-%s" % (self.intfid1, self.intfid1),
                            "%s-%s" % (self.intfid2, self.intfid2),
                            "%s-%s" % (self.intfid3, self.intfid3)                            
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
                }
                },
                "zoneId": 0
                }
            }
        }
        
        putGmsRestSession(GmsRestURL.GMS_OVERLAYS_CONFIG+"/regions", data3)


    def GMS_intf_label(self, lname):
        self.flag = 0
        self.lname = lname
        self.intfL = getGmsRestSession(GmsRestURL.GMS_INTERFACELABELS)
        self.step.genInfo(json.dumps(self.intfL, indent = 4))
        self.wg = self.intfL["wan"]
        self.lg = self.intfL["lan"]
        self.step.genInfo(json.dumps(self.wg, indent=4))
        self.step.genInfo(" ======================================= ")
        self.step.genInfo(json.dumps(self.lg, indent=4)) 
        if len(self.wg) != 0:        
            for key in list(self.wg.keys()):
                if self.wg[key]["name"] == self.lname:
                    self.gotit = self.wg[key]
                    self.flag = 1
                    break
        if len(self.lg) != 0:
            for key in list(self.lg.keys()):
                if self.lg[key]["name"] == self.lname:
                    self.gotit = self.lg[key]
                    self.flag = 1
                    break
        if self.flag == 0:
            raise AssertionError(" Can not find the intf name. ")
        return self.gotit            
        
        
        

        
    #########################################

    def AAtearDown(self):
        try:
            self.step.genStep('Restore all settings.')
            #self.noIPSLAInOverlay()
            time.sleep(30)
            #subnet_data = {
            #    "ipv4": [
            #        "<redacted-ip>/16",
            #        "<redacted-ip>/16",

            #    ],
            #    "ipv6": [
            #        "<redacted-ip>/16"
            #    ],
            #    "nonDefaultRoutes": "false"
            #}
            #res = postGmsRestSession(GmsRestURL.GMS_INTERNALSUBNETS2, subnet_data)

            #self.abortSendTrafficsByIperf()
            self.gmsrest.removeApplyOverlay()
            #self.gmsrest.delOverlays()

            #res1 = appliancePostBySp(RestURL.SUBNETS3_CONFIGURED, subnet, self.sps[0])
            #res1 = appliancePostBySp(RestURL.SUBNETS3_CONFIGURED, subnet, self.sps[1])
            #res1 = appliancePostBySp(RestURL.SUBNETS3_CONFIGURED, subnet, self.sps[2])
            #self.deleteAllACLPolicies()
            #self.clearAllTgInfos(self.tgs_info)
            list([x.close() for x in self.spsessions])
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)
