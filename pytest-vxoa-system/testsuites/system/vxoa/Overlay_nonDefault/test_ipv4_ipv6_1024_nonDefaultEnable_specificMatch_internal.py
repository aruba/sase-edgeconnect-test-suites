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
from testsuites.system.common.Flowlib import *
from testsuites.system.common.system_helpers import FlowsHelpers
from conftest import assert_equal
import pdb
import re
import pprint
import time


#@test(groups = ["overlay1", "", "", ""])
#@test(groups = ["", "", "", ""])

pytestmark = [
    pytest.mark.systest_vxoa_overlay_nondefault,
    pytest.mark.nondefault_route_ipv4_common,
    pytest.mark.test_ipv6_ipv4_1024_nonDefaultEnable_specificMatch_internal
]


class Test_ipv6_ipv4_1024_nonDefaultEnable_specificMatch_internal(FlowsHelpers,TestCase):
    def setUp(self):
        '''
             Test ospf route redistribute to bgp.
        '''
        self.step = StepGenerator(self.__class__.__doc__)
        self.drive_data = LoadDriveData.getDriveData(os.path.dirname(__file__)+"/drivedata.csv")
     
        # ECV
        self.sp_name = ['ECVA', 'ECVB']
        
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
        self.gmsrest = GmsRest()
        #self.tb = GmsTestGlobals.getTestbed().name
        
        self.tgs_name = ['ospfreg-tga1']
        self.tgs = createSpecificTgInfos(self.tgs_name, 'full')
        #self.tgs[0]['tgsess'].execute("nohup ping <redacted-ip>  &")        
                     
        self.step.genInfo('Testbed Params: %s' % self.tb_params)
        self.sp1_lan0 = self.tb_params['ecva-lan0-ip']
        self.step.genInfo( "sp1_lan0 = %s" % self.sp1_lan0)
        self.sp1_lan1 = self.tb_params['ecva-lan1-ip']
        self.step.genInfo( "sp1_lan1 = %s " % self.sp1_lan1)
        self.sp1_wan0 = self.tb_params['ecva-wan0-ip']
        self.step.genInfo( "sp1_wan0 = %s " % self.sp1_wan0)
        self.sp1_wan1 = self.tb_params['ecva-wan1-ip']
        self.step.genInfo( "sp1_wan1 = %s " % self.sp1_wan1)
        #self.sp1_wan2 = self.tb_params['ecva-wan2-ip']
        #self.step.genInfo( "sp1_wan2 = %s " % self.sp1_wan2)
        self.vra1_g1 = self.tb_params['VR1-g1']  #VRA
        self.step.genInfo( "vra1_g1 = %s " % self.vra1_g1)
        self.vra2_g1 = self.tb_params['VR2-g1']
        self.step.genInfo( "vra2_g1 = %s " % self.vra2_g1)        
        self.vra3_g1 = self.tb_params['VR5-g1']
        self.step.genInfo( "vra3_g1 = %s " % self.vra3_g1)        
        self.vra4_g1 = self.tb_params['VR6-g1']
        self.step.genInfo( "vra4_g1 = %s " % self.vra4_g1)
        #self.vrb5_g1 = self.tb_params['VRB5-g1']
        #self.step.genInfo( "vrb5_g1 = %s " % self.vrb5_g1)
        #self.vrb5_g2 = self.tb_params['VRB5-g2']
        #self.step.genInfo( "vrb5_g2 = %s " % self.vrb5_g2)
        #self.vrb5_g4 = self.tb_params['VRB5-g4']
        #self.step.genInfo( "vrb5_g4 = %s " % self.vrb5_g4)
        self.sp1Lan0, self.sp1_lan0_zero = self.sp2.SPNetwork(self.sp1_lan0)
        self.sp1Lan0_with_zero = self.sp1_lan0_zero + '/24'
        
        self.vrc1_g1 = self.tb_params['VR3-g1'] #VRC1-g1
        self.step.genInfo( "vrc1_g1 = %s " % self.vrc1_g1) 
        self.vrc1_g2 = self.tb_params['VR3-g2']
        self.step.genInfo( "vrc1_g2 = %s " % self.vrc1_g2)  
        self.vrc1g1, self.vrc1g1_zero=self.sp2.SPNetwork(self.tb_params['VR3-g1']) #VRC1-g1
        self.vrc1g2, self.vrc1g2_zero=self.sp2.SPNetwork(self.tb_params['VR3-g2'])
        self.vrc1g1_with_zero = self.vrc1g1_zero + '/24'
        self.vrc1g2_with_zero = self.vrc1g2_zero + '/24'

        self.tga1_eth1 = self.tb_params['ospfreg-tga1']
        self.step.genInfo( "self.tga1_eth1 = %s " % self.tga1_eth1 )
        self.tga2_eth1 = self.tb_params['ospfreg-tga2']
        self.step.genInfo( "self.tga2_eth1 = %s " % self.tga2_eth1 )
        self.tga1Eth1, self.tga1_eth1_zero = self.sp1.SPNetwork(self.tga1_eth1)
        self.tga1Eth1_with_zero =  self.tga1_eth1_zero + '/24'         
        
        
                
        self.lan0, self.lan0_zero=self.sp1.SPNetwork(self.tb_params['ecva-lan0-ip'])  
        self.lan1, self.lan1_zero=self.sp1.SPNetwork(self.tb_params['ecva-lan1-ip'])        
        self.wan0, self.wan0_zero=self.sp1.SPNetwork(self.tb_params['ecva-wan0-ip'])       
        self.wan1, self.wan1_zero=self.sp1.SPNetwork(self.tb_params['ecva-wan1-ip'])
        self.sprouterid=self.lan0+'.100'
        
        self.sp2_lan0 = self.tb_params['ecvb-lan0-ip'] #ecvc
        self.step.genInfo( "self.sp2_lan0 = %s " % self.sp2_lan0)
        self.sp2_lan1 = self.tb_params['ecvb-lan1-ip']
        self.step.genInfo( "self.sp2_lan1 = %s " % self.sp2_lan1)
        self.sp2_wan0 = self.tb_params['ecvb-wan0-ip']
        self.step.genInfo( "self.sp2_wan0 = %s " % self.sp2_wan0)
        self.sp2_wan1 = self.tb_params['ecvb-wan1-ip']
        self.step.genInfo( "self.sp2_wan1 = %s " % self.sp2_wan1)


        self.vrc1_g3 = self.tb_params['VR3-g3'] #VRC1-g3
        self.step.genInfo( "vrc1_g3 = %s " % self.vrc1_g3)
        self.sp2lan0, self.sp2lan0_zero=self.sp2.SPNetwork(self.tb_params['ecvb-lan0-ip'])
        self.sp2routerid=self.sp2lan0+'.100'

        
        self.vra1_g3 = self.tb_params['VR1-g2'] # VRA1-g3
        self.step.genInfo( "self.vra1_g3 = %s " % self.vra1_g3)
        self.vra2_g3 = self.tb_params['VR2-g2'] #VRA2-g3
        self.step.genInfo( "self.vra2_g3 = %s " % self.vra2_g3)
        #self.tga1_eth1 = self.tb_params['tga1-eth1']
        #self.step.genInfo( "self.tga1_eth1 = %s " % self.tga1_eth1)
        #self.tga2_eth1 = self.tb_params['tga2-eth1']
        #self.step.genInfo( "self.tga2_eth1 = %s " % self.tga2_eth1)
             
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

     

    def test_ipv4_ipv6_1024_nonDefaultEnable_specificMatch_internal(self):   
        self.sp1.remove_label()
        self.sp2.remove_label()  
        self.cleanup_ping()  
        spip1 = self.sps[0]["mgmt_addr"]
        spip2 = self.sps[1]["mgmt_addr"]           
        self.acl_name = "anything"
        self.ol = 'OTest7'   

        #fhipv4 = open("/root/svn/trunk/testsuites/system/vxoa/OSPF_tests/ipv4data512.txt", "r")
        fhipv4 = open(os.path.dirname(__file__) + "/ipv4data512.txt", "r")
        ar1 = []
        for line in fhipv4:
            self.step.genInfo(line)
            line = line.replace('\n', '')
            line = line + "/32"
            ar1.append(line)        
        self.step.genInfo( " ======================================================== ")        
        self.step.genInfo(ar1)            
        fhipv4.close()

        fhipv6 = open(os.path.dirname(__file__) + "/ipv6data512new.txt", "r")
        ar1ipv6 = []
        for line in fhipv6:
            self.step.genInfo(line)
            line = line.replace('\n', '')
            line = line + "/128"
            ar1ipv6.append(line)        
        self.step.genInfo( " ======================================================== ")        
        self.step.genInfo(ar1ipv6)            
        fhipv6.close()
        
        subnet_data = {
                          "ipv4": ar1,
                          "ipv6": ar1ipv6,
                          "nonDefaultRoutes": "true"
                      }
        
        res = postGmsRestSession(GmsRestURL.GMS_INTERNALSUBNETS2, subnet_data)
        
        # Check consider non default route is enabled.              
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
        self.step.genStep(" SET THE APPLIANCEs INTERFACE TO LABEL. ") 
        self.ospfc=['system router rtr3 ip %s label 1' % self.sp1_wan0 ]
        self.sp1.config_SP_OSPF(self.ospfc)  

        self.ospfc=['system router rtr3 ip %s label 1' % self.sp2_wan0 ]
        self.sp2.config_SP_OSPF(self.ospfc) 

        #create acl in appliances
        self.step.genStep("Add acl on both appliances.")
        for spsession in self.spsessions:
            spsession.execute('no access-list %s 10' % self.acl_name)
            spsession.execute("access-list %s 10 permit matchstr any" % self.acl_name)
        
        #create overlay AnyTraffic , appliance ACL, and apply overlay to appliance
        self.step.genStep(" CREATE OVERLAY AnyTraffic, appliance ACL, AND APPLY OVERLAY TO APPLIANCE. ")
        wanlabel = self.gmsrest.getWANLabels()
        self.step.genInfo(wanlabel) 
        
        #Do some clean up
        self.cleanup_Overlay(self.ol)        
        deleteTunnel(self.spsessions)          
            
        data = {"name": self.ol, "match": {"acl": self.acl_name},
                'boostTraffic': False,

                "overlayFallbackOption": 2,
                "wanPorts": {"primary": [1],
                             "backup": []},
                "internetPolicy": {"policyList": ["backhaul_via_overlay", "local_breakout"], 
                                    "localBreakout": {
                                           "primary": [] }                
                }
               }
               
        self.ol_id = self.gmsrest.addOverlay(data)
        self.step.genInfo(" THE OVERLAY ID: %s " % self.ol_id)
        appliances = getGmsRestSession(GmsRestURL.APPLIANCE)
        self.step.genInfo("THE LIST OF APPLIANCES: ")
        self.step.genInfo(json.dumps(appliances, indent = 4))
        #nepks_selected = map(lambda x: x['nePk'], filter(lambda x: x['hostName'] in ['ccospf-ecva', 'cchao-ecvc'], appliances))
        nepks_selected = [x['nePk'] for x in [x for x in appliances if x['hostName'] in ['ospfreg-ecva', 'ospfreg-ecvb']]]
        self.gmsrest.addApplyOverlays(nepk= nepks_selected, overlayid=self.ol_id)
        
        #check overlay is up
        self.step.genStep(" CHECK OVERLAY IS UP. ")
        #self.flowHelp = FlowsHelpers()
        #self.flowHelp.verifyTunnelsUpCount([self.spsessions[0]], 3, loops=40, interval=20, passthroughinclude=True)
        #self.flowHelp.verifyTunnelsUpCount([self.spsessions[1]], 3, loops=40, interval=20, passthroughinclude=True)
        self.verifyTunnelsUpCount([self.spsessions[0]], 2, loops=40, interval=20, passthroughinclude=False)
        self.verifyTunnelsUpCount([self.spsessions[1]], 2, loops=40, interval=20, passthroughinclude=False)

        #enable wan, lan subnet share in both SPs.
        self.ospfc=['system auto-subnet add-local-lan enable', 'system auto-subnet add-local-wan enable']
        self.sp2.config_SP_OSPF(self.ospfc)
        
        self.ospfc=['system auto-subnet add-local-lan enable', 'system auto-subnet add-local-wan enable']
        self.sp1.config_SP_OSPF(self.ospfc)

        #create static route to self.tga1_eth1 in SP1 and advertize to SP2
        self.step.genStep(" Config static route to self.tga1_eth1 in SP1 and advertize to SP2. ") 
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
        
                
        
        #ecvc gets route and advertize to ecva
        self.step.genStep(" SP2 OSPF WITH CISCO, LEARNS ROUTE AND ADVERTISE TO SP1. ")
        self.step.genStep(" In VRC1, config ospf area 0 and redistribute connected to ospf. ")              
        #vrc1=['config t', 'no router ospf 1', 'router ospf 1', 'router-id %s' % self.vrc1RouterId, 'network %s 0.0.0.255 area 0' % self.sp2lan0_zero, 'redistribute connected', 'exit', 'exit']
        vrc1 = ['config t', 'no router ospf 1', 'router ospf 1', 'router-id %s' % self.vr3RouterId,
                (('network %s 0.0.0.255 area 0')) % self.sp2lan0_zero, 'redistribute connected', 'exit', 'exit']
        for x in vrc1:
            # ret=self.cVRC1.TelnetCommand(x)
            ret = self.cVR3.TelnetCommand(x)
            print(ret)            
        self.step.genStep(" In SP2, config ospf area 0. ")  
        self.ospfc=['bgp disable', 'ospf disable', 'ospf router-id %s' % self.sp2routerid, 'ospf interface lan0', 'ospf enable']
        self.sp2.config_SP_OSPF(self.ospfc)         
            
        self.step.genStep("Verify SP2, VRC1 ospf is established ")
        self.isup=self.sp2.ChkOSPFNeighbor_State_Loop(self.vr3RouterId) #vrc1RouterId
        if self.isup == 'yes':
            self.step.genStep("OSPF neighbor %s, State is Up and Admin is Up" % self.vr3RouterId)
        else:
            self.step.genStep("OSPF neighbor %s, State is NOT up" % self.vr3RouterId)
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
            
        self.step.genInfo(" In SP2, enable advertize ospf to peers." )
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
        
        #ping from tga1
        self.tgs[0]['tgsess'].execute("nohup ping %s -c 10 &" % self.vrc1_g1)  
        #getit = self.getAndcheck_flowID()
        #if getit == 'no':
        #    raise AssertionError (" Can not find the correct latest flow id, the tunbug found not match the active flow from appliance. ")
            
        
           
        self.flowthings = Flowlib()
        
        #max1, seq1 = self.flowthings.latest_FlowID_rest(self.tga1_eth1, self.vrc1_g1)
        #detailInfo1 = self.flowthings.latestFlow_details(max1, seq1)
        max2, seq2 = self.flowthings.latest_FlowID_by_SP(RestURL.FLOWS_S1 % (self.tga1_eth1, self.vrc1_g1), self.sps[0], spip1)
        detailInfo1 = self.flowthings.flow_details_by_SP(max2, seq2, self.sps[0], spip1)
        # Get flow from SP1  
        noInternet = 0       
        self.step.genInfo('Supposed to have the flow detail : %s' % detailInfo1)
        self.step.genInfo(json.dumps(detailInfo1, indent=4))
           
        self.step.genInfo('Internet-Internet-SDWAN Fabric: %s' % detailInfo1["Internet"]["Internet"]["SDWAN Fabric"])
        #self.step.genInfo1('General-Route-Internet flow: %s' % detailInfo1["General"]["Route"]["Internet flow"])
        self.step.genInfo('General-Route-Subnet: %s' % detailInfo1["General"]["Route"]["Subnet"])
        subnetInfo = detailInfo1["General"]["Route"]["Subnet"]
        wanrouting = detailInfo1["General"]["Route"]["WAN routing"]
        flag1 = 0
        m1 = re.search(r'%s' % self.vrc1g1_with_zero, subnetInfo)
        m2 = re.search(r'_%s' % self.ol, wanrouting)
        if m1 != None and m2 != None and noInternet == 0:
            flag1 = 1
            self.step.genInfo(" Traffic go through overlay from SP1 to SP2. ")
        else:
            self.step.genInfo(" Traffic NOT go through overlay. ")
            assert_equal(flag1, '1')                
        

            
        # Get flow from SP2   
        
        flag2 = 0
        #max2, seq2 = self.flowthings.latest_FlowID_rest(self.tga1_eth1, self.vrc1_g1, app=2)    
        max20, seq20 = self.flowthings.latest_FlowID_by_SP(RestURL.FLOWS_S1 % (self.tga1_eth1, self.vrc1_g1), self.sps[1], spip2)         
        self.step.genInfo('The value : %s ' % self.sp1Lan0_with_zero)
        #detailInfo2 = self.flowthings.latestFlow_details(max2, seq2, app=2)
        detailInfo2 = self.flowthings.flow_details_by_SP(max20, seq20, self.sps[1], spip2)
        #self.step.genInfo('General-Route-SDWAN fabric: %s' % detailInfo2["General"]["Route"]["SDWAN fabric"])
        #self.step.genInfo('General-Route-Internet flow: %s' % detailInfo2["General"]["Route"]["Internet flow"])
        self.step.genInfo('General-Route-Subnet: %s' % detailInfo2["General"]["Route"]["Subnet"])
        self.step.genInfo('General-Route-Wan routing: %s' % detailInfo2["General"]["Route"]["WAN routing"])
        #sdwan = detailInfo2["General"]["Route"]["SDWAN fabric"]
        #internetflow = detailInfo2["General"]["Route"]["Internet flow"]
        subnetInfo = detailInfo2["General"]["Route"]["Subnet"]
        wanrouting = detailInfo2["General"]["Route"]["WAN routing"]                
        
        m1 = re.search(r'%s' % self.tga1Eth1_with_zero, subnetInfo)
        m2 = re.search(r'_%s' % self.ol, wanrouting)
        if m1 != None and m2 != None:
            flag2 = 1
            self.step.genInfo(" Traffic go through overlay from SP2 t SP1. ")
        else:
            self.step.genInfo(" Traffic NOT go through overlay from SP2 to SP1. ")
            assert_equal(flag2, '1')                                  
        
        self.tgs[0]['tgsess'].execute("killall -9 ping")    
        self.cleanup_ping()  
        
            
    def cleanup_Overlay(self, ol):     
        self.ol = ol   
        #get how many appliance and get the appliances are for this test case
        appliances = getGmsRestSession(GmsRestURL.APPLIANCE)
        self.step.genInfo("THE LIST OF APPLIANCES: ")
        self.step.genInfo(json.dumps(appliances, indent = 4))
        # self.nepks_selected = map(lambda x: x['nePk'], filter(lambda x: x['hostName'] in ['ccospf-ecva', 'cchao-ecvc'], appliances))
        self.nepks_selected = [x['nePk'] for x in [x for x in appliances if x['hostName'] in ['ospfreg-ecva', 'ospfreg-ecvb']]]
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
            

    def check_flowID(self, flow_id, max1):
        if int(max1) == int(self.flow_id):
            self.step.genInfo(" Found the correct latest flow id. ")
        else:
            self.step.genInfo(" Can not find the correct latest flow id, the tunbug found not match the active flow from appliance. ")  
            raise AssertionError (" Can not find the correct latest flow id, the tunbug found not match the active flow from appliance. ") 

    def cleanup_ping(self):
        allpid = self.tgs[0]['tgsess'].execute("ps -ax | grep ping")
        self.step.genInfo("All ping pid: %s" % allpid)
        allpid1 = allpid.split('\n')
        for x in allpid1:
            self.step.genInfo(x)
            self.step.genInfo(" ===================================== ")
            x1 = x.split()
            self.step.genInfo(x1)
            if x1[-1] == self.vrc1_g1:
                self.tgs[0]['tgsess'].execute("kill -9 %s" % x1[0])     
        for x in range(3):
            self.tgs[0]['tgsess'].execute("killall -9 ping")  

            
                  
    def tearDown(self):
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
        self.ospfc=['subnet %s nexthop %s advertize disable' % (self.tga1Eth1_with_zero, self.vra1_g1) ]
        self.sp1.config_SP_OSPF(self.ospfc) 
        self.ospfc=['no subnet %s nexthop %s' % (self.tga1Eth1_with_zero, self.vra1_g1) ]
        self.sp1.config_SP_OSPF(self.ospfc)
        self.ospfc=['subnet %s nexthop %s advertize disable' % (self.tga1Eth1_with_zero, self.vra1_g1) ]
        self.sp1.config_SP_OSPF(self.ospfc) 
        self.ospfc=['no subnet %s nexthop %s' % (self.tga1Eth1_with_zero, self.vra1_g1) ]
        self.sp1.config_SP_OSPF(self.ospfc)        
        self.ospfc=['subnet %s nexthop %s advertize disable' % (self.tga1Eth1_with_zero, self.vra1_g1) ]
        self.sp1.config_SP_OSPF(self.ospfc) 
        self.ospfc=['no subnet %s nexthop %s' % (self.tga1Eth1_with_zero, self.vra1_g1) ]
        self.sp1.config_SP_OSPF(self.ospfc)                
        self.ospfc = ['system auto-subnet ospf-redistribute disable']
        self.sp2.config_SP_OSPF(self.ospfc)
        self.ospfc=['ospf redistribute metric shared 0', 'ospf redistribute route-tag shared 0', 'ospf redistribute route-type shared 2', 'no ospf redistribute subnet-shared', 'no ospf interface lan0']
        self.sp2.config_SP_OSPF(self.ospfc)
        self.ospfc=['no system router rtr3 ip %s label' % self.sp2_wan0]
        self.sp2.config_SP_OSPF(self.ospfc)
        self.ospfc=['no system router rtr3 ip %s label' % self.sp1_wan0]
        self.sp1.config_SP_OSPF(self.ospfc)
        ret=self.cVRC1.TelnetList(['config t', 'no router ospf 1', 'exit'])
        self.gmsrest.removeApplyOverlay(overlayid=self.ol_id)                
        self.gmsrest.delOverlays(self.ol_id)
        self.cVR1.TelnetClose()
        self.cVR2.TelnetClose()
        self.cVR3.TelnetClose()
        self.cVR4.TelnetClose()
        #self.cVRC1.TelnetClose()
        self.spsessions[0].close()  
        self.spsessions[1].close()            
    
    
    
    
    
   
             
