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
    pytest.mark.systest_vxoa_overlay_nondefault,
    pytest.mark.nondefault_route_ipv4_common,
    pytest.mark.Test_ipv4_nonDefaultEnable_external_breakout_primary_secondary,
    pytest.mark.skip()
]
class Test_ipv4_nonDefaultEnable_external_breakout_primary_secondary(FlowsHelpers,TestCase):
    def setUp(self):
        '''
         author: cchao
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
        # pdb.set_trace()
        self.spsessions = [ApplianceSession(x) for x in self.sps]
        self.tb_params = ApMgmGlobals.getTestbed().testbed['parameters']
        self.sp1 = OSPF_SP_lib(self.spsessions[0], self.sps)
        self.sp2 = OSPF_SP_lib(self.spsessions[1], self.sps)
        self.gmsrest = GmsRest()
        # self.tb = GmsTestGlobals.getTestbed().name

        self.tgs_name = ['ospfreg-tga1']
        self.tgs = createSpecificTgInfos(self.tgs_name, 'full')
        # self.tgs[0]['tgsess'].execute("nohup ping <redacted-ip>  &")

        self.step.genInfo('Testbed Params: %s' % self.tb_params)
        self.sp1_lan0 = self.tb_params['ecva-lan0-ip']
        self.step.genInfo("sp1_lan0 = %s" % self.sp1_lan0)
        self.sp1_lan1 = self.tb_params['ecva-lan1-ip']
        self.step.genInfo("sp1_lan1 = %s " % self.sp1_lan1)
        self.sp1_wan0 = self.tb_params['ecva-wan0-ip']
        self.step.genInfo("sp1_wan0 = %s " % self.sp1_wan0)
        self.sp1_wan1 = self.tb_params['ecva-wan1-ip']
        self.step.genInfo("sp1_wan1 = %s " % self.sp1_wan1)
        # self.sp1_wan2 = self.tb_params['ecva-wan2-ip']
        # self.step.genInfo( "sp1_wan2 = %s " % self.sp1_wan2)
        self.vra1_g1 = self.tb_params['VR1-g1']  # VRA
        self.step.genInfo("vra1_g1 = %s " % self.vra1_g1)
        self.vra2_g1 = self.tb_params['VR2-g1']
        self.step.genInfo("vra2_g1 = %s " % self.vra2_g1)
        self.vra3_g1 = self.tb_params['VR5-g2']  # VRA3-g1
        self.step.genInfo("vra3_g1 = %s " % self.vra3_g1)
        self.vra4_g1 = self.tb_params['VR6-g2']  # VRA4-g1
        self.step.genInfo("vra4_g1 = %s " % self.vra4_g1)
        # self.vrb5_g1 = self.tb_params['VRB5-g1']
        # self.step.genInfo( "vrb5_g1 = %s " % self.vrb5_g1)
        # self.vrb5_g2 = self.tb_params['VRB5-g2']
        # self.step.genInfo( "vrb5_g2 = %s " % self.vrb5_g2)
        # self.vrb5_g4 = self.tb_params['VRB5-g4']
        # self.step.genInfo( "vrb5_g4 = %s " % self.vrb5_g4)
        self.sp1Lan0, self.sp1_lan0_zero = self.sp2.SPNetwork(self.sp1_lan0)
        self.sp1Lan0_with_zero = self.sp1_lan0_zero + '/24'

        self.vrc1_g1 = self.tb_params['VR3-g2']  # VRC1-g1
        self.step.genInfo("vrc1_g1 = %s " % self.vrc1_g1)
        self.vrc1_g2 = self.tb_params['VR3-g1']  # VRC1-g2
        self.step.genInfo("vrc1_g2 = %s " % self.vrc1_g2)
        self.vrc1g1, self.vrc1g1_zero = self.sp2.SPNetwork(self.tb_params['VR3-g2'])  # VRC1-g1
        self.vrc1g2, self.vrc1g2_zero = self.sp2.SPNetwork(self.tb_params['VR3-g1'])  # VRC1-g2
        self.vrc1g1_with_zero = self.vrc1g1_zero + '/24'
        self.vrc1g2_with_zero = self.vrc1g2_zero + '/24'

        self.tga1_eth1 = self.tb_params['ospfreg-tga1']
        self.step.genInfo("self.tga1_eth1 = %s " % self.tga1_eth1)
        self.tga2_eth1 = self.tb_params['ospfreg-tga2']
        self.step.genInfo("self.tga2_eth1 = %s " % self.tga2_eth1)
        self.tga1Eth1, self.tga1_eth1_zero = self.sp1.SPNetwork(self.tga1_eth1)
        self.tga1Eth1_with_zero = self.tga1_eth1_zero + '/24'

        self.lan0, self.lan0_zero = self.sp1.SPNetwork(self.tb_params['ecva-lan0-ip'])
        self.lan1, self.lan1_zero = self.sp1.SPNetwork(self.tb_params['ecva-lan1-ip'])
        self.wan0, self.wan0_zero = self.sp1.SPNetwork(self.tb_params['ecva-wan0-ip'])
        self.wan1, self.wan1_zero = self.sp1.SPNetwork(self.tb_params['ecva-wan1-ip'])
        self.sprouterid = self.lan0 + '.100'

        self.sp2_lan0 = self.tb_params['ecvb-lan0-ip']  # ecvc
        self.step.genInfo("self.sp2_lan0 = %s " % self.sp2_lan0)
        self.sp2_lan1 = self.tb_params['ecvb-lan1-ip']
        self.step.genInfo("self.sp2_lan1 = %s " % self.sp2_lan1)
        self.sp2_wan0 = self.tb_params['ecvb-wan0-ip']
        self.step.genInfo("self.sp2_wan0 = %s " % self.sp2_wan0)
        self.sp2_wan1 = self.tb_params['ecvb-wan1-ip']
        self.step.genInfo("self.sp2_wan1 = %s " % self.sp2_wan1)

        self.vrc1_g3 = self.tb_params['VR3-g3']  # VRC1-g3
        self.step.genInfo("vrc1_g3 = %s " % self.vrc1_g3)
        self.sp2lan0, self.sp2lan0_zero = self.sp2.SPNetwork(self.tb_params['ecvb-lan0-ip'])
        self.sp2routerid = self.sp2lan0 + '.100'

        self.vra1_g3 = self.tb_params['VR1-g2']  # VRA1-g3
        self.step.genInfo("self.vra1_g3 = %s " % self.vra1_g3)
        self.vra2_g3 = self.tb_params['VR2-g2']  # VRA2-g3
        self.step.genInfo("self.vra2_g3 = %s " % self.vra2_g3)
        # self.tga1_eth1 = self.tb_params['tga1-eth1']
        # self.step.genInfo( "self.tga1_eth1 = %s " % self.tga1_eth1)
        # self.tga2_eth1 = self.tb_params['tga2-eth1']
        # self.step.genInfo( "self.tga2_eth1 = %s " % self.tga2_eth1)

        # VR1
        testbed = unittest_globals.UnitTestGlobals.getTestbed()
        vrs = testbed.VRs()
        pp = pprint.PrettyPrinter(indent=4)
        pp.pprint(vrs)
        self.step.genInfo(vrs)
        IpAddr1 = vrs[0]['mgmt_addr']
        self.step.genInfo(" The first telnet ip: %s" % IpAddr1)
        UserName1 = vrs[0]['login']
        PassWord1 = vrs[0]['password']
        Port1 = 23
        self.cVR1 = TelnetTools(IpAddr1, UserName1, PassWord1, Port1)
        self.vr1 = OSPF_VR_lib()
        self.vrnum1 = self.vr1.getVRNum(vrs[0]['name'])
        self.cVR1.TelnetOpen()
        self.cVR1.TelnetCommand('terminal length 0')
        self.vr1RouterId = '100.1.1.' + self.vrnum1
        self.step.genInfo(" self.vr1RouterId : %s" % self.vr1RouterId)

        # VR2
        # pdb.set_trace()
        IpAddr2 = vrs[1]['mgmt_addr']
        self.step.genInfo(" VR2 telnet ip: %s" % IpAddr2)
        UserName2 = vrs[1]['login']
        PassWord2 = vrs[1]['password']
        Port2 = 23
        self.cVR2 = TelnetTools(IpAddr2, UserName2, PassWord2, Port2)
        self.vr2 = OSPF_VR_lib()
        self.vrnum2 = self.vr2.getVRNum(vrs[1]['name'])
        self.cVR2.TelnetOpen()
        self.cVR2.TelnetCommand('terminal length 0')
        self.vr2RouterId = '100.1.1.' + self.vrnum2

        # VR3
        # pdb.set_trace()
        IpAddr3 = vrs[2]['mgmt_addr']
        self.step.genInfo(" VR3 telnet ip: %s" % IpAddr3)
        UserName3 = vrs[2]['login']
        PassWord3 = vrs[2]['password']
        Port3 = 23
        self.cVR3 = TelnetTools(IpAddr3, UserName3, PassWord3, Port3)
        self.vr3 = OSPF_VR_lib()
        self.vrnum3 = self.vr3.getVRNum(vrs[2]['name'])
        self.cVR3.TelnetOpen()
        self.cVR3.TelnetCommand('terminal length 0')
        self.vr3RouterId = '100.1.1.' + self.vrnum3

        # VR4
        # pdb.set_trace()
        IpAddr4 = vrs[3]['mgmt_addr']
        self.step.genInfo(" VR4 telnet ip: %s" % IpAddr4)
        UserName4 = vrs[3]['login']
        PassWord4 = vrs[3]['password']
        Port4 = 23
        self.cVR4 = TelnetTools(IpAddr4, UserName4, PassWord4, Port4)
        self.vr4 = OSPF_VR_lib()
        self.vrnum4 = self.vr4.getVRNum(vrs[3]['name'])
        self.cVR4.TelnetOpen()
        self.cVR4.TelnetCommand('terminal length 0')
        self.vr4RouterId = '100.1.1.' + self.vrnum4

        # VR5
        # pdb.set_trace()
        IpAddr5 = vrs[4]['mgmt_addr']
        self.step.genInfo(" VR5 telnet ip: %s" % IpAddr5)
        UserName5 = vrs[4]['login']
        PassWord5 = vrs[4]['password']
        Port5 = 23
        self.cVRC1 = TelnetTools(IpAddr5, UserName5, PassWord5, Port5)
        self.vr5 = OSPF_VR_lib()
        self.vrnum5 = self.vr5.getVRNum(vrs[4]['name'])
        self.cVRC1.TelnetOpen()
        self.cVRC1.TelnetCommand('terminal length 0')
        self.vrc1RouterId = '100.1.1.' + self.vrnum5

    def test_ipv4_nonDefaultEnable_external_breakout_primary_secondary(self):
        # enable non default route feature
        self.sp1.remove_label()
        self.sp2.remove_label()  
        self.sp1.AdminUpWan(['wan0', 'wan1', 'wan2'])
        self.sp2.AdminUpWan(['wan0', 'wan1'])
        self.cleanup_ping()        
        spip1 = self.sps[0]["mgmt_addr"]
        spip2 = self.sps[1]["mgmt_addr"]         
        self.acl_name = "anything"
        self.ol = 'OTest7'             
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
        self.step.genStep(" SET THE APPLIANCEs INTERFACE TO LABEL. ") 
        self.ospfc=['system router rtr3 ip %s label 1' % self.sp1_wan0 ]
        self.sp1.config_SP_OSPF(self.ospfc)  

        self.ospfc=['system router rtr4 ip %s label 2' % self.sp1_wan1 ]
        self.sp1.config_SP_OSPF(self.ospfc) 
                
        #self.ospfc=['system router rtr5 ip %s label 3' % self.sp1_wan2 ]
        #self.sp1.config_SP_OSPF(self.ospfc)
                
        self.ospfc=['system router rtr3 ip %s label 1' % self.sp2_wan0 ]
        self.sp2.config_SP_OSPF(self.ospfc) 

        self.ospfc=['system router rtr4 ip %s label 2' % self.sp2_wan1 ]
        self.sp2.config_SP_OSPF(self.ospfc)
        
        # create acl in appliances
        self.step.genStep("Add acl on both appliances.")
        for spsession in self.spsessions:
            spsession.execute('no access-list %s 10' % self.acl_name)
            spsession.execute("access-list %s 10 permit matchstr any" % self.acl_name)
        
        # create overlay AnyTraffic , appliance ACL, and apply overlay to appliance
        self.step.genStep(" CREATE OVERLAY AnyTraffic, appliance ACL, AND APPLY OVERLAY TO APPLIANCE. ")
        wanlabel = self.gmsrest.getWANLabels()
        self.step.genInfo(wanlabel) 
        
        # Do some clean up
        self.cleanup_Overlay(self.ol)        
        deleteTunnel(self.spsessions)          
            
        data = {"name": self.ol, "match": {"acl": self.acl_name},
                'boostTraffic': False,

                "overlayFallbackOption": 2,
                "wanPorts": {"primary": [1],
                             "backup": []},
                "internetPolicy": {"policyList": ["local_breakout"], 
                                    "localBreakout": {
                                           "primary": ["2"],"backup": ["3"] }                
                }
               }
        
        self.ol_id = self.gmsrest.addOverlay(data)
        self.step.genInfo(" THE OVERLAY ID: %s " % self.ol_id)
        appliances = getGmsRestSession(GmsRestURL.APPLIANCE)
        self.step.genInfo("THE LIST OF APPLIANCES: ")
        self.step.genInfo(json.dumps(appliances, indent = 4))
        nepks_selected = [x['nePk'] for x in [x for x in appliances if x['hostName'] in ['ospfreg-ecva', 'ospfreg-ecvb']]]
        self.gmsrest.addApplyOverlays(nepk= nepks_selected, overlayid=self.ol_id)    
        
        # check overlay is up
        self.step.genStep(" CHECK OVERLAY IS UP. ")
        #self.flowHelp = FlowsHelpers()
        self.verifyTunnelsUpCount([self.spsessions[0]], 2, loops=40, interval=20, passthroughinclude=False)
        self.verifyTunnelsUpCount([self.spsessions[1]], 2, loops=40, interval=20, passthroughinclude=False)
        
        # enable wan, lan subnet share in both SPs.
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

        #Check SP1 has no specific route
        output1 = self.sp1.Show_Subnet_Dump(self.vrc1g1_with_zero)
        self.step.genInfo(output1)
        if output1 == 1:
            self.step.genInfo(" Please remove the specific route %s in SP1 route table. ")
            rm1 = "subnet %s nexthop %s advertize disable" % (self.vrc1g1_with_zero, self.vrc1_g2)
            self.spsessions[1].execute(rm1)
            
        if output1 == 1:
            for x in range(10):
                time.sleep(5)
                output1 = self.sp1.Show_Subnet_Dump(self.vrc1_g1)
                if output1 == 0:
                    break
        if output1 == 1:
            self.step.genInfo(" Still found specific route in SP1 route table, please remove it. ")
            assert_equal(output1, 0)
        
        #Check SP1 has local default route or not. If found one, delete it.      
        flag1, self.out2=self.sp1.find_ipv4_local_default_route()
        self.step.genInfo("=====================================")
        self.step.genInfo( self.out2)
        if flag1 == 'no':
            self.step.genInfo(' Not find local user defined default route. ')
        else:
            localD = (('subnet 0.0.0.0/0 nexthop %s')) % self.vra4_g1   
            self.step.genInfo(" create local default route. ")        
            self.spsessions[0].execute((("subnet 0.0.0.0/0 nexthop %s")) % self.vra4_g1) 

        #Check SP1 has remote default route or not. If found one, delete it.          
        flag2 = self.sp1.find_ipv4_remote_default_route()
        self.step.genInfo("=====================================")
        self.step.genInfo(flag2)
        if flag2 == 'no':
            self.step.genInfo(' Not find remote default route in SP1. ')
        else:
            self.step.genInfo(' Disable default route in SP2 and not advertize to SP1. ')
            Droute = (('subnet 0.0.0.0/0 nexthop %s ')) % self.vrc1_g2 + ' advertize disable'   
            self.spsessions[1].execute(Droute)
            
        #Check SP1 has no remote 0.0.0.0/0 from SP2
        for y in range(5):
            time.sleep(5)
            flag2 = self.sp1.find_ipv4_remote_default_route()       
            self.step.genInfo("=====================================")
            self.step.genInfo(flag2)
            if flag2 == 'no':
                self.step.genInfo(" Did not find remote default route from SP2 in SP1. ")
                break
                
        if flag2 == 'yes':
            self.step.genInfo(" Can not find remote default route in SP1. ")
            assert_equal(flag2, 'no')

        #ping from tga1
        self.step.genStep(" IN tga1, PING %s " % self.vrc1_g1)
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
        self.step.genInfo('Internet-Internet-SDWAN Fabric: %s' % detailInfo1["Internet"]["Internet"]["SDWAN Fabric"])
        self.step.genInfo('General-Route-Internet flow: %s' % detailInfo1["General"]["Route"]["Internet flow"])
        #self.step.genInfo('General-Route-Subnet: %s' % detailInfo1["General"]["Route"]["Subnet"])
        self.step.genInfo('General-Route-Wan routing: %s' % detailInfo1["General"]["Route"]["WAN routing"])
        sdwan = detailInfo1["Internet"]["Internet"]["SDWAN Fabric"]
        internetflow = detailInfo1["General"]["Route"]["Internet flow"]
        #subnetInfo = detailInfo1["General"]["Route"]["Subnet"]
        wanrouting = detailInfo1["General"]["Route"]["WAN routing"]               
        flag1 = 0

        # General-Route-Wan routing: Policy drop------------ 0531

        m1 = re.search(r'Passthrough_', wanrouting)
        m2 = re.search(r'nexthop_%s_wan1' % self.vra4_g1, wanrouting)
        if m1 != None and internetflow == 'Yes' and m2 != None :
            flag1 = 1
            self.step.genInfo(" External flow, internet policy - traffic forward out break out primary which is SP1 wan1. ")
        else:
            self.step.genInfo(" Should be External flow, traffic should forward out break out primary which is SP1 wan1. ")
            assert_equal(flag1, '1')
            
        # Get flow from SP2   
        self.step.genStep(" Get the 2nd appliace the latest flow id. ")  
        #self.flow_id = self.sp1.getFlowID(self.vrc1_g1)
        #max2, seq2 = self.flowthings.latest_FlowID_rest(self.tga1_eth1, self.vrc1_g1, app=2)
        #self.check_flowID(self.flow_id, max1)               
        #detailInfo2 = self.flowthings.latestFlow_details(max2, seq2, app=2)
        max2, seq2 = self.flowthings.latest_FlowID_by_SP(RestURL.FLOWS_S1 % (self.tga1_eth1, self.vrc1_g1), self.sps[1], spip2)
        detailInfo2 = self.flowthings.flow_details_by_SP(max2, seq2, self.sps[1], spip2)             
        #self.step.genInfo('General-Route-SDWAN fabric: %s' % detailInfo2["General"]["Route"]["SDWAN fabric"])
        self.step.genInfo('General-Route-Internet flow: %s' % detailInfo2["General"]["Route"]["Internet flow"])
        #self.step.genInfo('General-Route-Subnet: %s' % detailInfo2["General"]["Route"]["Subnet"])
        self.step.genInfo('General-Route-Wan routing: %s' % detailInfo2["General"]["Route"]["WAN routing"])
        #sdwan = detailInfo2["General"]["Route"]["SDWAN fabric"]
        internetflow = detailInfo2["General"]["Route"]["Internet flow"]
        #subnetInfo = detailInfo2["General"]["Route"]["Subnet"]
        wanrouting = detailInfo2["General"]["Route"]["WAN routing"]        
        m1 = re.search(r'_%s' % self.ol, wanrouting)
        
        if m1 != None and internetflow == 'Yes':
            flag1 = 1
            self.step.genInfo(" INternal flow, traffic go through overlay. ")
        else:
            self.step.genInfo(" Should be internal flow, traffic should go through overlay. ")
            assert_equal(flag1, '1')      
        self.tgs[0]['tgsess'].execute("kill -9 %s" % realid)
        for x in range(3):
            self.tgs[0]['tgsess'].execute("killall -9 ping")

    def cleanup_Overlay(self, ol):     
        self.ol = ol   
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

    def check_flowID(self, flow_id, maxnum):
        self.step.genInfo("value of flow_id : %s" % flow_id)
        self.step.genInfo("value of maxnum : %s" % maxnum)
        if int(maxnum) == int(flow_id):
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
        remoteD = (('subnet 0.0.0.0/0 nexthop %s advertize disable')) % self.vrc1_g2
        self.spsessions[1].execute(remoteD)
        remoteD1 = (('no subnet 0.0.0.0/0 nexthop %s')) % self.vrc1_g2
        self.spsessions[1].execute(remoteD1) 
        #Check SP1 does not have remote 0.0.0.0/0 from SP2
        for y in range(15):
            time.sleep(5)
            flag2 = self.sp1.find_ipv4_remote_default_route()       
            self.step.genInfo("=====================================")
            self.step.genInfo(flag2)
            if flag2 == 'no':
                self.step.genInfo(" Not found remote default route from SP2 in SP1 any more. ")
                break
                
        if flag2 == 'yes':
            self.step.genInfo(" Still found remote default route in SP1. ")
            assert_equal(flag2, 'no')        

        self.ospfc=['subnet %s nexthop %s advertize disable' % (self.tga1Eth1_with_zero, self.vra1_g1) ]
        self.sp1.config_SP_OSPF(self.ospfc) 
        self.ospfc=['no subnet %s nexthop %s' % (self.tga1Eth1_with_zero, self.vra1_g1) ]
        self.sp1.config_SP_OSPF(self.ospfc) 

            
        self.ospfc=['no system router rtr3 ip %s label' % self.sp2_wan0]
        self.sp2.config_SP_OSPF(self.ospfc)
        self.ospfc=['no system router rtr4 ip %s label' % self.sp2_wan1]
        self.sp2.config_SP_OSPF(self.ospfc)        
        self.ospfc=['no system router rtr3 ip %s label' % self.sp1_wan0]
        self.sp1.config_SP_OSPF(self.ospfc)   
        self.ospfc=['no system router rtr4 ip %s label' % self.sp1_wan1]
        self.sp1.config_SP_OSPF(self.ospfc) 
        #self.ospfc=['no system router rtr5 ip %s label' % self.sp1_wan2]
        #self.sp1.config_SP_OSPF(self.ospfc)
        remoteD = (('subnet 0.0.0.0/0 nexthop %s advertize disable')) % self.vra4_g1
        self.spsessions[0].execute(remoteD)
        remoteD1 = (('no subnet 0.0.0.0/0 nexthop %s')) % self.vra4_g1
        self.spsessions[0].execute(remoteD1)        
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
             
