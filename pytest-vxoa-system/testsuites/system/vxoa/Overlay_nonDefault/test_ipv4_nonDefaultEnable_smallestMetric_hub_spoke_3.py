import lab_credentials
import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *
from api.common.cli_dependency import *
from api.common.vrcli import *
from api.common.gmsrestsession import *
from api.common.appliancerestsession import *
from api.common.vmwaretools import *
from testsuites.system.common.TelnetTools import *
from testsuites.system.common.OSPF_SP_lib import *
from testsuites.system.common.OSPF_VR_lib import *
from testsuites.system.common.system_helpers import *
from testsuites.system.common.Flowlib import *
from conftest import assert_equal
import pdb
import re
import pprint
import time

pytestmark = [
    pytest.mark.overlay1,
    pytest.mark.hub3
]

class Test_ipv4_nonDefaultEnable_smallestMetric_hub_spoke_3(TestCase):
    def setUp(self):
        '''
          author: cchao
        '''
        self.step = StepGenerator(self.__class__.__doc__)
        self.drive_data = LoadDriveData.getDriveData(os.path.dirname(__file__)+"/drivedata.csv")
     
        # ECV
        self.sp_name = ['ECVA', 'ECVC', 'ECVD']
        
        self.sps = []
        for name in self.sp_name:
            sp_conf = ApMgmGlobals.getApplianceByIndex(name)
            self.sps.append(sp_conf)
            print(" *** *** *** ")
            print(self.sps[0])
            print(" *** *** *** ")
        #pdb.set_trace()
        self.spsessions = [ApplianceSession(x) for x in self.sps]
        self.tb_params = ApMgmGlobals.getTestbed().testbed['parameters']
        self.sp1=OSPF_SP_lib(self.spsessions[0], self.sps)
        self.sp2=OSPF_SP_lib(self.spsessions[1], self.sps)
        self.sp3=OSPF_SP_lib(self.spsessions[2])
        self.gmsrest = GmsRest()
        #self.tb = GmsTestGlobals.getTestbed().name

        self.tgs_name = ['ospfreg-tga1']
        self.tgs = createSpecificTgInfos(self.tgs_name, 'full')    
        
        self.step.genInfo('Testbed Params: %s' % self.tb_params)
        self.sp1_lan0 = self.tb_params['ecva-lan0-ip']
        self.step.genInfo( "self.sp1_lan0 = %s" % self.sp1_lan0)
        self.sp1_lan1 = self.tb_params['ecva-lan1-ip']
        self.step.genInfo( "self.sp1_lan1 = %s " % self.sp1_lan1)
        self.sp1_wan0 = self.tb_params['ecva-wan0-ip']
        self.step.genInfo( "self.sp1_wan0 = %s " % self.sp1_wan0)
        self.sp1_wan1 = self.tb_params['ecva-wan1-ip']
        self.step.genInfo( "self.sp1_wan1 = %s " % self.sp1_wan1)
        self.sp2_lan0 = self.tb_params['ecvc-lan0-ip']
        self.step.genInfo( "self.sp2_lan0 = %s " % self.sp2_lan0)
        self.sp2_lan1 = self.tb_params['ecvc-lan1-ip']
        self.step.genInfo( "self.sp2_lan1 = %s " % self.sp2_lan1)
        self.sp2_wan0 = self.tb_params['ecvc-wan0-ip']
        self.step.genInfo( "self.sp2_wan0 = %s " % self.sp2_wan0)
        self.sp2_wan1 = self.tb_params['ecvc-wan1-ip']
        self.step.genInfo( "self.sp2_wan1 = %s " % self.sp2_wan1)
        self.sp3_lan0 = self.tb_params['ecvd-lan0-ip']
        self.step.genInfo( "self.sp3_lan0 = %s " % self.sp3_lan0)
        self.sp3_lan1 = self.tb_params['ecvd-lan1-ip']
        self.step.genInfo( "self.sp3_lan1 = %s " % self.sp3_lan1)
        self.sp3_wan0 = self.tb_params['ecvd-wan0-ip']
        self.step.genInfo( "self.sp3_wan0 = %s " % self.sp3_wan0)
        self.sp3_wan1 = self.tb_params['ecvd-wan1-ip']
        self.step.genInfo( "self.sp3_wan1 = %s " % self.sp3_wan1)

        
        self.vra1_g1 = self.tb_params['VRA1-g1']
        self.step.genInfo( "vra1_g1 = %s " % self.vra1_g1)
        self.vra2_g1 = self.tb_params['VRA2-g1']
        self.step.genInfo( "vra2_g1 = %s " % self.vra2_g1)        
        self.vra3_g1 = self.tb_params['VRA3-g1']
        self.step.genInfo( "vra3_g1 = %s " % self.vra3_g1)        
        self.vra4_g1 = self.tb_params['VRA4-g1']
        self.step.genInfo( "vra4_g1 = %s " % self.vra4_g1)
        self.sp1Lan0, self.sp1_lan0_zero = self.sp2.SPNetwork(self.sp1_lan0)
        self.sp1Lan0_with_zero = self.sp1_lan0_zero + '/24'

        self.tga1_eth1 = self.tb_params['tga1-eth1']
        self.step.genInfo( "self.tga1_eth1 = %s " % self.tga1_eth1 )
        self.tga2_eth1 = self.tb_params['tga2-eth1']
        self.step.genInfo( "self.tga2_eth1 = %s " % self.tga2_eth1 )
        self.tga1Eth1, self.tga1_eth1_zero = self.sp1.SPNetwork(self.tga1_eth1)
        self.tga1Eth1_with_zero =  self.tga1_eth1_zero + '/24'       
        
        self.vrc1_g1 = self.tb_params['VRC1-g1']
        self.step.genInfo( "vrc1_g1 = %s " % self.vrc1_g1) 
        self.vrc1_g2 = self.tb_params['VRC1-g2']
        self.step.genInfo( "vrc1_g2 = %s " % self.vrc1_g2)  
        self.vrc1g1, self.vrc1g1_zero=self.sp2.SPNetwork(self.tb_params['VRC1-g1'])
        self.vrc1g2, self.vrc1g2_zero=self.sp2.SPNetwork(self.tb_params['VRC1-g2'])  
        self.vrc1g1_with_zero = self.vrc1g1_zero + '/24'
        self.vrc1g2_with_zero = self.vrc1g2_zero + '/24'

        
        self.lan0, self.lan0_zero=self.sp1.SPNetwork(self.tb_params['ecva-lan0-ip'])  
        self.lan1, self.lan1_zero=self.sp1.SPNetwork(self.tb_params['ecva-lan1-ip'])        
        self.wan0, self.wan0_zero=self.sp1.SPNetwork(self.tb_params['ecva-wan0-ip'])       
        self.wan1, self.wan1_zero=self.sp1.SPNetwork(self.tb_params['ecva-wan1-ip'])
        self.sprouterid=self.lan0+'.100'
        

        self.vrc1_g3 = self.tb_params['VRC1-g3']
        self.step.genInfo( "vrc1_g3 = %s " % self.vrc1_g3)
        self.sp2lan0, self.sp2lan0_zero=self.sp2.SPNetwork(self.tb_params['ecvc-lan0-ip'])
        self.sp2routerid=self.sp2lan0+'.100'

        
        self.vra1_g3 = self.tb_params['VRA1-g3']
        self.step.genInfo( "self.vra1_g3 = %s " % self.vra1_g3)
        self.vra2_g3 = self.tb_params['VRA2-g3']
        self.step.genInfo( "self.vra2_g3 = %s " % self.vra2_g3)
        self.vrd2_g1 = self.tb_params['VRD2-g1']
        self.step.genInfo( "self.vrd2_g1 = %s " % self.vrd2_g1)
        self.vrd2_g2 = self.tb_params['VRD2-g2']
        self.step.genInfo( "self.vrd2_g2 = %s " % self.vrd2_g2)  
        self.vrd3_g1 = self.tb_params['VRD3-g1']
        self.step.genInfo( "self.vrd3_g1 = %s " % self.vrd3_g1)
        self.vrd3_g2 = self.tb_params['VRD3-g2']
        self.step.genInfo( "self.vrd3_g2 = %s " % self.vrd3_g2)  
        self.vrd1_g1 = self.tb_params['VRD1-g1']
        self.step.genInfo( "self.vrd1_g1 = %s " % self.vrd1_g1)
        self.vrc2_g4 = self.tb_params['VRC2-g4']
        self.step.genInfo( "self.vrc2_g4 = %s " % self.vrc2_g4)


             
        # VR1        
        testbed = unittest_globals.UnitTestGlobals.getTestbed()
        vrs = testbed.VRs()
        pp=pprint.PrettyPrinter(indent=4)
        pp.pprint(vrs)                 
        IpAddr1 = vrs[0]['mgmt_addr']
        self.step.genInfo( " The first telnet ip: %s" % IpAddr1)
        UserName1 = vrs[0]['login']
        PassWord1 = vrs[0]['password']
        Port1 = 23
        self.cVR1 = TelnetTools(IpAddr1, UserName1, PassWord1, Port1)
        self.vr1=OSPF_VR_lib()
        self.vrnum1 = self.vr1.getVRNum(vrs[0]['name'])
        self.cVR1.TelnetOpen()
        self.cVR1.TelnetCommand('terminal length 0')
        self.vr1RouterId='100.1.1.'+self.vrnum1
        self.step.genInfo( " self.vr1RouterId : %s" % self.vr1RouterId)
                   
        # VR2    
        #pdb.set_trace()               
        IpAddr2 = vrs[1]['mgmt_addr']
        UserName2 = vrs[1]['login']
        PassWord2 = vrs[1]['password']
        Port2 = 23
        self.cVR2 = TelnetTools(IpAddr2, UserName2, PassWord2, Port2)
        self.vr2=OSPF_VR_lib()
        self.vrnum2 = self.vr2.getVRNum(vrs[1]['name'])
        self.cVR2.TelnetOpen()
        self.cVR2.TelnetCommand('terminal length 0')
        self.vr2RouterId='100.1.1.'+self.vrnum2
                
        # VR3      
        #pdb.set_trace()       
        IpAddr3 = vrs[2]['mgmt_addr']
        UserName3 = vrs[2]['login']
        PassWord3 = vrs[2]['password']
        Port3 = 23
        self.cVR3 = TelnetTools(IpAddr3, UserName3, PassWord3, Port3)
        self.vr3=OSPF_VR_lib()
        self.vrnum3 = self.vr3.getVRNum(vrs[2]['name'])
        self.cVR3.TelnetOpen()
        self.cVR3.TelnetCommand('terminal length 0')
        self.vr3RouterId='100.1.1.'+self.vrnum3


        # VR4      
        #pdb.set_trace()       
        IpAddr4 = vrs[3]['mgmt_addr']
        UserName4 = vrs[3]['login']
        PassWord4 = vrs[3]['password']
        Port4 = 23
        self.cVR4 = TelnetTools(IpAddr4, UserName4, PassWord4, Port4)
        self.vr4=OSPF_VR_lib()
        self.vrnum4 = self.vr4.getVRNum(vrs[3]['name'])
        self.cVR4.TelnetOpen()
        self.cVR4.TelnetCommand('terminal length 0')
        self.vr4RouterId='100.1.1.'+self.vrnum4
      
      
        # VR5      
        #pdb.set_trace()       
        IpAddr5 = vrs[4]['mgmt_addr']
        UserName5 = vrs[4]['login']
        PassWord5 = vrs[4]['password']
        Port5 = 23
        self.cVRC1 = TelnetTools(IpAddr5, UserName5, PassWord5, Port5)
        self.vr5=OSPF_VR_lib()
        self.vrnum5 = self.vr5.getVRNum(vrs[4]['name'])
        self.cVRC1.TelnetOpen()
        self.cVRC1.TelnetCommand('terminal length 0')
        self.vrc1RouterId='100.1.1.'+self.vrnum5        

        

    def test_ipv4_nonDefaultEnable_smallestMetric_hub_spoke_3(self): 
        #enable non default route feature
        self.cleanup_before_run()
        self.cleanup_ping()         

        self.acl_name = "anything"
        self.ol = 'OTest7'     
        spip1 = self.sps[0]["mgmt_addr"]
        spip2 = self.sps[1]["mgmt_addr"]
        spip3 = self.sps[2]["mgmt_addr"]

 
        # CHANGE AD on hub to make source from Spoke1 and Spoke2 have the same AD
        self.ospfc=['system admin-distance subnet-shared 10', 'system admin-distance remote-ospf 10']
        self.sp1.config_SP_OSPF(self.ospfc)  
 
        self.step.genStep(" ENABLE NON DEFAULT ROUTE FEATURE. ")
        subnet_data = {
                          "ipv4": [
                            (lab_credentials.get('ip_2899') + "/16"),
                            (lab_credentials.get('ip_3021') + "/16"),
                    
                          ],
                          "ipv6": [
                            (lab_credentials.get('ip6_0836') + "/16")
                          ],
                          "nonDefaultRoutes": "true"
                      }    
        
        res = postGmsRestSession(GmsRestURL.GMS_INTERNALSUBNETS2, subnet_data)
        self.step.genInfo(res)
        
        out1 = getGmsRestSession(GmsRestURL.GMS_INTERNALSUBNETS2)
        self.step.genInfo(out1)
        nondefault = out1['nonDefaultRoutes']
        self.step.genInfo("the nondefault : %s" % nondefault)
        if nondefault == True:   
            self.step.genInfo(" NON DEFAULT ROUTE feature is enabled. ")
        else:
            self.step.genInfo(" NON DEFAULT ROUTE feature is NOT enabled. ")    
            raise AssertionError(" == NON DEFAULT ROUTE feature is NOT enabled. Please check the reason. == ")  
        
        # HOW TO SET THE APPLIANCE INTERFACE TO LABEL    
        self.step.genStep(" SET THE APPLIANCEs INTERFACE TO LABEL. Set SP1 wan0, SP2 wan0 label MPLS. Set SP1 wan1, SP3 wan1 label Internet.") 
        self.ospfc=['system router rtr3 ip %s label 1' % self.sp1_wan0 ]
        self.sp1.config_SP_OSPF(self.ospfc)  

        self.ospfc=['system router rtr3 ip %s label 1' % self.sp2_wan0 ]
        self.sp2.config_SP_OSPF(self.ospfc) 
        
        self.ospfc=['system router rtr4 ip %s label 2' % self.sp1_wan1 ]
        self.sp1.config_SP_OSPF(self.ospfc)  

        self.ospfc=['system router rtr4 ip %s label 2' % self.sp3_wan1 ]
        self.sp3.config_SP_OSPF(self.ospfc)         
        
        #create acl in appliances
        self.step.genStep("Add acl on both appliances.")
        for spsession in self.spsessions:
            spsession.execute('no access-list %s 10' % self.acl_name)
            spsession.execute("access-list %s 10 permit matchstr any" % self.acl_name)

        #get how many appliance and get the appliances are for this test case
        appliances = getGmsRestSession(GmsRestURL.APPLIANCE)
        self.step.genInfo("THE LIST OF APPLIANCES: ")
        self.step.genInfo(json.dumps(appliances, indent = 4))
        self.nepks_selected = [x['nePk'] for x in [x for x in appliances if x['hostName'] in ['ccospf-ecva', 'cchao-ecvc']]]
        self.step.genInfo("Here is self.nepks_selected : %s " % self.nepks_selected)
        

        #delete the overlay applied on appliance      
        ol_applied_data = getGmsRestSession(GmsRestURL.GMS_OVERLAYS_ASSOCIATION)
        self.step.genInfo("THE value of ol_applied_data : %s" % ol_applied_data)
        for ol_id in ol_applied_data:
            if len(ol_applied_data[ol_id]) > 0:
                for nepk_id in ol_applied_data[ol_id]:
                    if nepk_id in self.nepks_selected:
                        self.gmsrest.removeApplyOverlay(nepk=nepk_id, overlayid=ol_id)        

        #get the existing overlay id                
        ols = self.gmsrest.getOverlays()
        self.step.genInfo(json.dumps(ols, indent=4))
        ids = [x['id'] for x in ols]
        self.step.genInfo("Here is ids : %s" % ids)
        self.ids_select = [x['id'] for x in [x for x in ols if x['name'] == self.ol]]
        self.step.genInfo("Here is self.ids_select : %s" % self.ids_select)

        #delete the overlay which has the same same as the one will be created in the next step.                
        for id in self.ids_select:
            self.gmsrest.delOverlays(id=id)
            
        deleteTunnel(self.spsessions)    

            
        #create overlay AnyTraffic , appliance ACL, and apply overlay to appliance
        self.step.genStep(" CREATE OVERLAY AnyTraffic, appliance ACL, AND APPLY OVERLAY TO APPLIANCE. ")
        wanlabel = self.gmsrest.getWANLabels()
        self.step.genInfo(wanlabel) 
          
        data = {
            "name": self.ol,
            "topology": {
             "topologyType": 2,
             "hubs": [
              "0.NE"
             ],
             #"useRegions": false
            },
            "match": {
             "acl": self.acl_name
            },
            "brownoutThresholds": {
             "loss": 0,
             "latency": 0,
             "jitter": 0
            },
            "wanPorts": {
             "primary": [
              "1",
              "2"
             ],
             "backup": [],
             "multiCrossConnect": {}
            },
            "bondingPolicy": 1,
            #"useBackupOnBrownout": false,
            "trafficClass": "3",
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
             }
            },
            #"boostTraffic": false,
            "overlayFallbackOption": "1",
            "lanDscp": "trust-lan",
            "wanDscp": "ef",
            "internetPolicy": {
              "policyList": [
              "local_breakout",
              "backhaul_via_overlay"
             ],
              "localBreakout": {
                "primary": [],
                "backup": []
             }
            },
            "hubInternetPolicies": {},
            "zoneId": 0
        }

        
        self.ol_id = self.gmsrest.addOverlay(data)
        self.step.genInfo(" THE OVERLAY ID: %s " % self.ol_id)
        appliances = getGmsRestSession(GmsRestURL.APPLIANCE)
        self.step.genInfo("THE LIST OF APPLIANCES: ")
        self.step.genInfo(json.dumps(appliances, indent = 4))
        self.nepks_selected = [x['nePk'] for x in [x for x in appliances if x['hostName'] in ['ccospf-ecva', 'cchao-ecvc', 'ecvd']]]
        self.gmsrest.addApplyOverlays(nepk= self.nepks_selected, overlayid=self.ol_id)    
        
        #check overlay is up
        self.step.genStep(" CHECK OVERLAY IS UP. ")
        self.flowHelp = FlowsHelpers()
        self.flowHelp.verifyTunnelsUpCount([self.spsessions[0]], 6, loops=40, interval=20, passthroughinclude=True)
        self.flowHelp.verifyTunnelsUpCount([self.spsessions[1]], 3, loops=40, interval=20, passthroughinclude=True)
        self.flowHelp.verifyTunnelsUpCount([self.spsessions[2]], 3, loops=40, interval=20, passthroughinclude=True)
        
        #enable wan, lan subnet share in both SPs.
        self.ospfc=['system auto-subnet add-local-lan enable', 'system auto-subnet add-local-wan enable']
        self.sp2.config_SP_OSPF(self.ospfc)
        
        self.ospfc=['system auto-subnet add-local-lan enable', 'system auto-subnet add-local-wan enable']
        self.sp1.config_SP_OSPF(self.ospfc)
        
        #create static route to self.tga1_eth1 in SP1 and advertise to SP2
        self.step.genStep(" Config static route to self.tga1_eth1 in SP1 and advertise to SP2. ") 
        self.ospfc=['subnet %s nexthop %s' % (self.tga1Eth1_with_zero, self.vra1_g1) ]
        self.sp1.config_SP_OSPF(self.ospfc)         
        found = 0            
        self.step.genStep(" In SP2, check %s is in SP2 . " % self.tga1Eth1_with_zero)
        for x in range(10):
            self.step.genInfo(" ======================================================= ")
            self.step.genInfo('X VALUE: %s' % x)
            time.sleep(10)
            flag1 = self.sp2.Show_Subnet_Dump(self.tga1Eth1_with_zero)
            self.step.genInfo(flag1)
            if flag1 == 1:
                self.step.genInfo(" Found %s in SP2 subnet route table " % self.tga1Eth1_with_zero)
                found = 1
                break
            else:
                self.step.genInfo(" Not find %s in SP2 subnet route table " % self.tga1Eth1_with_zero)
        if found == 0:
            self.step.genInfo(" CAN NOT FIND %s in SP2 subnet route table " % self.tga1Eth1_with_zero)        
            raise AssertionError (" == Not find %s in SP2 subnet route table " % self.tga1Eth1_with_zero)        
        
                
        
       
        #ecvc gets route and advertise to ecva
        self.step.genStep(" SP2 OSPF WITH CISCO, LEARNS ROUTE AND ADVERTISE TO SP1. ")
        self.step.genStep(" In VRC1, config ospf area 0 and redistribute connected to ospf. ")              
        vrc1=['config t', 'no router ospf 1', 'router ospf 1', 'router-id %s' % self.vrc1RouterId, (('network %s 0.0.0.255 area 0')) % self.sp2lan0_zero, 'redistribute connected', 'exit', 'exit']
        for x in vrc1:
            ret=self.cVRC1.TelnetCommand(x)
            print(ret)            
        self.step.genStep(" In SP2, config ospf area 0. ")  
        self.ospfc=['bgp disable', 'ospf disable', 'ospf router-id %s' % self.sp2routerid, 'ospf interface lan0', 'ospf enable']
        self.sp2.config_SP_OSPF(self.ospfc)         
            
        self.step.genStep("Verify SP2, VRC1 ospf is established ")
        self.isup=self.sp2.ChkOSPFNeighbor_State_Loop(self.vrc1RouterId)         
        if self.isup == 'yes':
            self.step.genStep("OSPF neighbor %s, State is Up and Admin is Up" % self.vrc1RouterId)
        else:
            self.step.genStep("OSPF neighbor %s, State is NOT up" % self.vrc1RouterId)
            assert_equal(self.isup,'yes')                    
                     
 
        self.step.genStep(" In SP2, check %s is in SP2 . " % self.vrc1g1_with_zero)
        found=0
        for x in range(10):
            time.sleep(10)
            flag1 = self.sp2.SPRoute(self.vrc1g1_with_zero)
            self.step.genInfo(flag1)
            self.step.genInfo(" Count number: %s" % x)
            if flag1 == 1:
                self.step.genInfo(" Found %s in SP2 subnet route table " % self.vrc1g1_with_zero)
                found = 1
                break
            else:
                self.step.genInfo(" Not find %s in SP2 subnet route table " % self.vrc1g1_with_zero)
                
        if found == 0:
                self.step.genInfo(" CAN NOT FIND %s in SP2 subnet route table " % self.vrc1g1_with_zero)        
                raise AssertionError(" == Not find %s in SP2 subnet route table == " % self.vrc1g1_with_zero)
            
        self.step.genInfo(" In SP2, enable advertise ospf to peers." )
        self.ospfc=['system auto-subnet ospf-redistribute enable']
        self.sp2.config_SP_OSPF(self.ospfc)
        
        self.step.genStep(" In SP1, check %s is in SP1 . " % self.vrc1g1_with_zero)
        for x in range(10):
            time.sleep(10)
            flag1 = self.sp1.SPRoute(self.vrc1g1_with_zero)
            self.step.genInfo(flag1)
            if flag1 == 1:
                self.step.genInfo(" Found %s in SP1 subnet route table " % self.vrc1g1_with_zero)
                found = 1
                break
            else:
                self.step.genInfo(" Not find %s in SP1 subnet route table " % self.vrc1g1_with_zero)
        if found == 0:
            self.step.genInfo(" CAN NOT FIND %s in SP1 subnet route table " % self.vrc1g1_with_zero)        
            raise AssertionError(" == Not find %s in SP1 subnet route table " % self.vrc1g1_with_zero)

        
        #create static route to destination 10.18.136/24 in SP3 and advertise to SP1
        self.step.genStep(" Config static route to destination %s in SP3 and advertise to SP1. " % self.vrc1_g1) 
        self.ospfc=['subnet %s nexthop %s' % (self.vrc1g1_with_zero, self.vrc2_g4) ]
        self.sp3.config_SP_OSPF(self.ospfc)  
        self.step.genStep("Change SP3 %s route metric to 19" % self.vrc1g1_with_zero)        
        self.ospfc=['subnet %s nexthop %s interface default metric 19' % (self.vrc1g1_with_zero, self.vrc2_g4)]
        self.sp3.config_SP_OSPF(self.ospfc)            
   
        lst1 = self.sp1.Show_Subnet_Dump_list(self.vrc1g1_with_zero)
        self.step.genInfo(" ========================================================= ")
        self.step.genInfo(lst1)
        for x in lst1:
            x1 = x.split()
            self.step.genInfo(x1)
            m1 = re.search(r'LRN_SPS', x1[-1])
            m2 = re.search(r'%s' % self.sp3_wan1, x1[-1])
            m3 = re.search(r'%s' % self.sp2_wan0, x1[-1])
            if m1 != None:
                if m2 != None:
                    self.step.genInfo("match m2 %s " % self.sp3_wan1)               
                elif m3 != None:
                    self.step.genInfo("match m3 %s " % self.sp2_wan0)
                else: 
                    self.step.genInfo("Not match neither m2 %s nor m3 %s " % (self.sp3_wan1, self.sp2_wan0))
            else:
                self.step.genInfo("Found %s, but not from remote SPs" % self.vrc1g1_with_zero )
        
                
        # CHANGE AD on hub to make source from Spoke1 and Spoke2 have the same AD
        self.ospfc=['system admin-distance local 10', 'system admin-distance remote-ospf 10']
        self.sp1.config_SP_OSPF(self.ospfc)        
        time.sleep(5)        
        
        
        # CHECK SP1 HAS THE ROUTE FROM SP3 WITH METRIC 19
        self.step.genStep("Check Hub has %s with metric 19" % self.vrc1g1_with_zero)    
        flg1 = 0  
        z = 0        
        if z <= 9:
            time.sleep(20)
            lst1 = self.sp1.Show_Subnet_Dump_list(self.vrc1g1_with_zero)
            self.step.genInfo(" ========================================================= ")
            self.step.genInfo(lst1)
            for x in lst1:
                x1 = x.split()
                for y in x1:
                    m1 = re.search(r'metric', y)
                    if m1 != None:
                        idx = x1.index(y)
                        idx = idx+1
                        metricnum = x1[idx]
                        self.step.genInfo("metric num: %s" % metricnum)
                        if metricnum == "19":
                            z = 10
                            flg1 = flg1+1
                            break
            z = z + 1                            
        
        if flg1 == 0:
            raise AssertionError(" == Not find %s with metric 19 in SP1. == " % self.vrc1g1_with_zero)        
        
        
        
        #ping from tga1
        self.step.genStep(" IN VRA1, PING %s  " % self.vrc1_g1)
        out1 = self.tgs[0]['tgsess'].execute("nohup ping %s -c 9000 &" % self.vrc1_g1)
        self.step.genInfo(out1)
        m1 = re.search(r'\s\d+', out1)
        if m1 != None:
            realid = m1.group()
            self.step.genInfo("realid: %s" % realid)
        else:
            raise AssertionError (" Can not get tg ping process id. ")   
        
        # Get flow from SP1
        self.flowthings = Flowlib()
        self.step.genStep(" Get the 1st appliace the latest flow id. ")  
        #self.flow_id = self.sp1.getFlowID(self.vrc1_g1)
        #max1, seq1 = self.flowthings.latest_FlowID_rest(self.tga1_eth1, self.vrc1_g1)
        #self.check_flowID(self.flow_id, max1)        
        #detailInfo1 = self.flowthings.latestFlow_details(max1, seq1)
        max1, seq1 = self.flowthings.latest_FlowID_by_SP(RestURL.FLOWS_S1 % (self.tga1_eth1, self.vrc1_g1), self.sps[0], spip1)
        detailInfo1 = self.flowthings.flow_details_by_SP(max1, seq1, self.sps[0], spip1)        
        self.step.genInfo('Internet-Internet-SDWAN Fabric: %s' % detailInfo1["Internet"]["Internet"]["SDWAN Fabric"])
        #self.step.genInfo('General-Route-Internet flow: %s' % detailInfo1["General"]["Route"]["Internet flow"])
        self.step.genInfo('General-Route-Subnet: %s' % detailInfo1["General"]["Route"]["Subnet"])
        self.step.genInfo('General-Route-Wan routing: %s' % detailInfo1["General"]["Route"]["WAN routing"])
        sdwan = detailInfo1["Internet"]["Internet"]["SDWAN Fabric"]
        #internetflow = detailInfo1["General"]["Route"]["Internet flow"]
        subnetInfo = detailInfo1["General"]["Route"]["Subnet"]
        wanrouting = detailInfo1["General"]["Route"]["WAN routing"]        
        flag1 = 0                  
        m1 = re.search(r'19', subnetInfo)
        m2 = re.search(r'Non-Local', subnetInfo)       
        if m1 != None and m2 != None:
            flag1 = 1
            self.step.genInfo(" Traffic go through overlay from SP1 to SP2. ")
        else:
            self.step.genInfo(" Traffic NOT go through overlay. ")
            assert_equal(flag1, '1')   

        # stop the ping
        self.cleanup_ping()
            
 
        # CHANGE METRIC BACK TO 50 FROM 19 IN SP3
        self.step.genStep("Change SP3 %s route metric back to 50 from 19" % self.vrc1g1_with_zero)    
        self.ospfc=['subnet %s nexthop %s advertise disable' % (self.vrc1g1_with_zero, self.vrc2_g4) ]
        self.sp3.config_SP_OSPF(self.ospfc)      
        self.ospfc=['no subnet %s nexthop %s' % (self.vrc1g1_with_zero, self.vrc2_g4) ]
        self.sp3.config_SP_OSPF(self.ospfc)            
        self.ospfc=['subnet %s nexthop %s interface default metric 50' % (self.vrc1g1_with_zero, self.vrc2_g4)]
        self.sp3.config_SP_OSPF(self.ospfc)          

        
        self.step.genStep("Check Hub has %s with metric 50" % self.vrc1g1_with_zero)    
        flg1 = 0 
        z = 0        
        if z <= 19:
            time.sleep(20)
            lst1 = self.sp1.Show_Subnet_Dump_list(self.vrc1g1_with_zero)
            self.step.genInfo(" ========================================================= ")
            self.step.genInfo(lst1)
            for x in lst1:
                x1 = x.split()
                for y in x1:
                    m1 = re.search(r'metric', y)
                    if m1 != None:
                        idx = x1.index(y)
                        idx = idx+1
                        metricnum = x1[idx]
                        self.step.genInfo("metric num: %s" % metricnum)
                        if metricnum == "50":
                            z = 10
                            flg1 = 1
                            break
            z = z + 1                            
        
        if flg1 == 0:
            raise AssertionError(" == Not find %s with metric 50 in SP1. == " % self.vrc1g1_with_zero)         
        
        #ping from tga1
        self.step.genStep(" IN VRA1, PING %s  " % self.vrc1_g1)
        out1 = self.tgs[0]['tgsess'].execute("nohup ping %s -c 9000 &" % self.vrc1_g1)
        self.step.genInfo(out1)
        m1 = re.search(r'\s\d+', out1)
        if m1 != None:
            realid = m1.group()
            self.step.genInfo("realid: %s" % realid)
        else:
            raise AssertionError (" Can not get tg ping process id. ")   
        
        # Get flow from SP1
        self.flowthings = Flowlib()
        self.step.genStep(" Get the 1st appliace the latest flow id. ")  
        #self.flow_id = self.sp1.getFlowID(self.vrc1_g1)
        #max1, seq1 = self.flowthings.latest_FlowID_rest(self.tga1_eth1, self.vrc1_g1)
        #self.check_flowID(self.flow_id, max1)        
        #detailInfo1 = self.flowthings.latestFlow_details(max1, seq1)
        max2, seq2 = self.flowthings.latest_FlowID_by_SP(RestURL.FLOWS_S1 % (self.tga1_eth1, self.vrc1_g1), self.sps[0], spip1)
        detailInfo1 = self.flowthings.flow_details_by_SP(max2, seq2, self.sps[0], spip1)        
        #self.step.genInfo('General-Route-SDWAN fabric: %s' % detailInfo1["General"]["Route"]["SDWAN fabric"])
        #self.step.genInfo('General-Route-Internet flow: %s' % detailInfo1["General"]["Route"]["Internet flow"])
        self.step.genInfo('General-Route-Subnet: %s' % detailInfo1["General"]["Route"]["Subnet"])
        self.step.genInfo('General-Route-Wan routing: %s' % detailInfo1["General"]["Route"]["WAN routing"])
        #sdwan = detailInfo1["General"]["Route"]["SDWAN fabric"]
        #internetflow = detailInfo1["General"]["Route"]["Internet flow"]
        subnetInfo = detailInfo1["General"]["Route"]["Subnet"]
        wanrouting = detailInfo1["General"]["Route"]["WAN routing"]        
        flag1 = 0          
        m1 = re.search(r'20', subnetInfo)
        m2 = re.search(r'Non-Local', subnetInfo)
        m3 = re.search(r'_cchao-ecvc_%s' % self.ol, wanrouting)
        if m1 != None and m2 != None and m3 != None:
            flag1 = 1
            self.step.genInfo(" Traffic go through overlay from SP1 to SP2. ")
        else:
            self.step.genInfo(" Traffic NOT go through overlay. ")
            assert_equal(flag1, '1')   


        # Get flow from SP2   
        self.step.genStep(" Get the 2nd appliace the latest flow id. ")  
        max20, seq20 = self.flowthings.latest_FlowID_by_SP(RestURL.FLOWS_S1 % (self.tga1_eth1, self.vrc1_g1), self.sps[1], spip2)              
        detailInfo2 = self.flowthings.flow_details_by_SP(max20, seq20, self.sps[1], spip2)
        #self.step.genInfo('General-Route-SDWAN fabric: %s' % detailInfo2["General"]["Route"]["SDWAN fabric"])
        #self.step.genInfo('General-Route-Internet flow: %s' % detailInfo2["General"]["Route"]["Internet flow"])
        self.step.genInfo('General-Route-Subnet: %s' % detailInfo2["General"]["Route"]["Subnet"])
        self.step.genInfo('General-Route-Wan routing: %s' % detailInfo2["General"]["Route"]["WAN routing"])
        #sdwan = detailInfo2["General"]["Route"]["SDWAN fabric"]
        #internetflow = detailInfo2["General"]["Route"]["Internet flow"]
        subnetInfo = detailInfo2["General"]["Route"]["Subnet"]
        wanrouting = detailInfo2["General"]["Route"]["WAN routing"]        
        flag1 = 0       
        m1 = re.search(r'%s' % self.tga1Eth1_with_zero, subnetInfo)
        m2 = re.search(r'_%s' % self.ol, wanrouting)
        if m1 != None and m2 != None:
            flag1 = 1
            self.step.genInfo(" Traffic go through overlay from SP2 to SP1. ")
        else:
            self.step.genInfo(" Traffic from SP2 to SP1 NOT go through overlay. ")
            assert_equal(flag1, '1')                  


        self.tgs[0]['tgsess'].execute("kill -9 %s" % realid)
        for x in range(3):
            self.tgs[0]['tgsess'].execute("killall -9 ping")   

            
    def cleanup_before_run(self):
        self.sp1.remove_label()
        self.sp2.remove_label() 
        self.sp3.remove_label()    
        self.sp1.AdminUpWan(['wan0', 'wan1', 'wan2'])
        self.sp2.AdminUpWan(['wan0', 'wan1'])
        self.sp3.AdminUpWan(['wan0', 'wan1'])    
        self.ospfc=['system admin-distance local 1' ]
        self.sp1.config_SP_OSPF(self.ospfc)
        self.ospfc=['system admin-distance remote-ospf 20' ]
        self.sp1.config_SP_OSPF(self.ospfc)            
              

    def cleanup_ping(self):
        allpid = self.tgs[0]['tgsess'].execute("ps -ax | grep ping")
        self.step.genInfo("All ping pid: %s" % allpid)
        allpid1 = allpid.split('\n')
        for x in allpid1:
            #self.step.genInfo(x)
            self.step.genInfo(" ===================================== ")
            x1 = x.split()
            self.step.genInfo(x1)
            if x1[-1] == self.vrc1_g1:
                self.tgs[0]['tgsess'].execute("kill -9 %s" % x1[0])    
        for x in range(3):
            self.tgs[0]['tgsess'].execute("killall -9 ping")   

            
    def check_flowID(self, flow_id, maxnum):
        self.step.genInfo("value of flow_id : %s" % flow_id)
        self.step.genInfo("value of maxnum : %s" % maxnum)
        if int(maxnum) == int(flow_id):
            self.step.genInfo(" Found the correct latest flow id. ")
        else:
            self.step.genInfo(" Can not find the correct latest flow id, the tunbug found not match the active flow from appliance. ")  
            raise AssertionError (" Can not find the correct latest flow id, the tunbug found not match the active flow from appliance. ") 


    def cleanup_Overlay(self, ol):     
        self.ol = ol   
        #get how many appliance and get the appliances are for this test case
        appliances = getGmsRestSession(GmsRestURL.APPLIANCE)
        self.step.genInfo("THE LIST OF APPLIANCES: ")
        self.step.genInfo(json.dumps(appliances, indent = 4))
        self.nepks_selected = [x['nePk'] for x in [x for x in appliances if x['hostName'] in ['ccospf-ecva', 'cchao-ecvc', 'ecvd']]]
        self.step.genInfo("Here is self.nepks_selected : %s " % self.nepks_selected)
        

        #delete the overlay applied on appliance      
        ol_applied_data = getGmsRestSession(GmsRestURL.GMS_OVERLAYS_ASSOCIATION)
        self.step.genInfo("THE value of ol_applied_data : %s" % ol_applied_data)
        for ol_id in ol_applied_data:
            if len(ol_applied_data[ol_id]) > 0:
                for nepk_id in ol_applied_data[ol_id]:
                    if nepk_id in self.nepks_selected:
                        self.gmsrest.removeApplyOverlay(nepk=nepk_id, overlayid=ol_id)        

        #get the existing overlay id                
        ols = self.gmsrest.getOverlays()
        self.step.genInfo(json.dumps(ols, indent=4))
        ids = [x['id'] for x in ols]
        self.step.genInfo("Here is ids : %s" % ids)
        self.ids_select = [x['id'] for x in [x for x in ols if x['name'] == self.ol]]
        self.step.genInfo("Here is self.ids_select : %s" % self.ids_select)

        #delete the overlay which has the same same as the one will be created in the next step.                
        for id in self.ids_select:
            self.gmsrest.delOverlays(id=id)
        

            
                  
    def tearDown(self):
        self.cleanup_ping()
        clearAllTgInfos(self.tgs)
        subnet_data = {
                          "ipv4": [
                            (lab_credentials.get('ip_2899') + "/16"),
                            (lab_credentials.get('ip_3021') + "/16"),
                    
                          ],
                          "ipv6": [
                            (lab_credentials.get('ip6_0836') + "/16")
                          ],
                          "nonDefaultRoutes": "false"
                      }
        res = postGmsRestSession(GmsRestURL.GMS_INTERNALSUBNETS2, subnet_data) 
        self.ospfc=['subnet %s nexthop %s advertise disable' % (self.tga1Eth1_with_zero, self.vra1_g1) ]
        self.sp1.config_SP_OSPF(self.ospfc) 
        self.ospfc=['no subnet %s nexthop %s' % (self.tga1Eth1_with_zero, self.vra1_g1) ]
        self.sp1.config_SP_OSPF(self.ospfc)         
        self.ospfc=['system admin-distance local 10', 'system admin-distance remote-ospf 20']
        self.sp1.config_SP_OSPF(self.ospfc)     
        
        self.ospfc=['subnet %s nexthop %s advertise disable' % (self.vrc1g1_with_zero, self.vrc2_g4) ]
        self.sp3.config_SP_OSPF(self.ospfc)      
        self.ospfc=['no subnet %s nexthop %s' % (self.vrc1g1_with_zero, self.vrc2_g4) ]
        self.sp3.config_SP_OSPF(self.ospfc)         

        self.ospfc=['system admin-distance local 1' ]
        self.sp1.config_SP_OSPF(self.ospfc)
        self.ospfc=['system admin-distance remote-ospf 20' ]
        self.sp1.config_SP_OSPF(self.ospfc)            
        
        self.ospfc = ['system auto-subnet ospf-redistribute disable']
        self.sp2.config_SP_OSPF(self.ospfc)
        self.ospfc=['ospf redistribute metric shared 0', 'ospf redistribute route-tag shared 0', 'ospf redistribute route-type shared 2', 'no ospf redistribute subnet-shared', 'no ospf interface lan0']
        self.sp2.config_SP_OSPF(self.ospfc)
        self.ospfc=['no system router rtr3 ip %s label' % self.sp2_wan0]
        self.sp2.config_SP_OSPF(self.ospfc)
        self.ospfc=['no system router rtr3 ip %s label' % self.sp1_wan0]
        self.sp1.config_SP_OSPF(self.ospfc)
        self.ospfc=['no system router rtr4 ip %s label' % self.sp1_wan1 ]
        self.sp1.config_SP_OSPF(self.ospfc)  

        self.ospfc=['no system router rtr4 ip %s label' % self.sp3_wan1 ]
        self.sp3.config_SP_OSPF(self.ospfc)           
        
        
        ret=self.cVRC1.TelnetList(['config t', 'no router ospf 1', 'exit'])
        self.gmsrest.removeApplyOverlay(overlayid=self.ol_id)                
        self.gmsrest.delOverlays(self.ol_id)
        self.cVR1.TelnetClose()
        self.cVR2.TelnetClose()
        self.cVR3.TelnetClose()
        self.cVR4.TelnetClose()
        self.cVRC1.TelnetClose()        
        self.spsessions[0].close()  
        self.spsessions[1].close()        
        self.spsessions[2].close()    
