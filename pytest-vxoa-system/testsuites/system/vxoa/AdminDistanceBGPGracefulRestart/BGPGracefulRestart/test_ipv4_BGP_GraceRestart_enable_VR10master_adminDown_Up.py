import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *
from api.common.cli_dependency import *
from api.common.vrcli import *
from testsuites.system.common.TelnetTools import *
from testsuites.system.common.OSPF_SP_lib import *
from testsuites.system.common.OSPF_VR_lib import *
from testsuites.system.common.system_mega_tun_helpers import *
from testsuites.system.common.system_helpers import *
from testsuites.system.common.Flowlib import *
from conftest import assert_equal
import pdb
import re
import pprint
import time

pytestmark = [
    pytest.mark.systemtest_vxoa_bgp_graceful_restart,
    pytest.mark.bgpGR_common,
    pytest.mark.flipAdmin1,
    pytest.mark.fromfirstGroup,
    pytest.mark.newGROUPbgp
]

class Test_ipv4_BGP_GracefulRestart_enable_VR10master_adminDown_Up(SystemVxoaBGPGracefulRestart, TestCase):
    """
    VXOA-: 
    author: cchao
    """
    def init(self):
        self.step = StepGenerator(self.__class__.__doc__)
        self.drive_data = LoadDriveData.getDriveData(os.path.dirname(__file__)+"/drivedata.csv")
        #self.step.genInfo(" TestCase: ospf_tunnel_remtLearn_advertizeOut_Metric_ChkNoTagRoute.py " )
        self.step.genInfo(" Admin down VR10, SP2 bgp tear down for few minutes, SP2 bgp will re-establish with VR11. SP2 should keep the route, traffic should keep going." )
        #self.step.genInfo(" Config SP1 static route to destination. Now SP1 has one local static to destination and one remote static to destination." )
        #self.appliance_vrrp_ip = ' <redacted-ip>'
        #self.crouter_vrrp_ip = '<redacted-ip>'
        #self.crouter_vrrp_ip_to_tg = '<redacted-ip>'
        
        self.crouter_vrrp_ip = self.sp2lan0 + '.' +'254'
        self.step.genInfo(self.crouter_vrrp_ip)
        self.crouter_vrrp_ip_to_tg = self.tgb1Eth1 + '.' + '254'
        self.step.genInfo(self.crouter_vrrp_ip_to_tg)


        self.crouterVRRPIP, self.crouterVRRPIP_zero = self.sp1.SPNetwork(self.crouter_vrrp_ip)
        self.crouterVRRPIP_with_zero =  self.crouterVRRPIP_zero + '/24'  

        self.crouterVRRPtoTG, self.crouterVRRPtoTG_zero = self.sp1.SPNetwork(self.crouter_vrrp_ip_to_tg)
        self.crouterVRRPtoTG_with_zero =  self.crouterVRRPtoTG_zero + '/24'  


        
    def test_ipv4_BGP_GracefulRestart_enable_VR10master_adminDown_Up(self): 
        # Clean up and config bgp and vrrp
        self.systemVxoaBGPGracefulRestartTemp()     
        #self.sp2.Check_BGP_GracefulRestart_status('Yes')

        # Check SP2 have the bgp route.         
        self.check_SP_has_route()                
        # Check SP1 has the route
        self.CHECK_SP1_HAS_Route()                
        
                
        
        # Admin down on VR10 interface
        self.step.genStep(" VR10 gig 2 interface down. ")
        lst1 = ['config t', 'interface gig 2 ', 'shutdown']
        for x in lst1:
            self.vrs[0]['vr_sess'].execute(x)
                
        # Check route is still in SP2
        self.check_SP_has_route()   
        # Check SP1 has the route
        self.CHECK_SP1_HAS_Route() 

        

        self.step.genStep(" Wait 60 seconds after VR10 gig 2 interface admin down. ")
        time.sleep(60)

        
        # Check route is still in SP2
        self.check_SP_has_route()   
        # Check SP1 has the route
        self.CHECK_SP1_HAS_Route()


        self.step.genStep(" IN tga1, PING %s " % self.tgb1_eth1)
        self.step.genStep(" Send traffic from end to end, tga1 to tgb1, no lost packet. ")
        self.tgs[0]['tgsess'].execute("nohup ping %s -c 9000000000 -s 1000 &" % self.tgb1_eth1)
        #self.tgs[0]['tgsess'].execute("nohup ping %s -c 9000000000 &" % self.tgb1_eth1)
        # The first 60 seconds.
        self.step.genInfo(" Waite traffic going for 60 seconds ...the first wait. ")
        time.sleep(60)
        
        max1, seq1 = self.flowthings.latest_FlowID_by_SP(RestURL.FLOWS_S1 % (self.tga1_eth1, self.tgb1_eth1), self.sps[0], self.spip1)
        detailInfo1 = self.flowthings.flow_details_by_SP(max1, seq1, self.sps[0], self.spip1)
        self.step.genInfo(json.dumps(detailInfo1, indent=4))
       
                
        max2, seq2 = self.flowthings.latest_FlowID_by_SP(RestURL.FLOWS_S1 % (self.tga1_eth1, self.tgb1_eth1), self.sps[1], self.spip2)
        detailInfo2 = self.flowthings.flow_details_by_SP(max2, seq2, self.sps[1], self.spip2)
        self.step.genInfo(json.dumps(detailInfo2, indent=4))   

        self.step.genInfo(" Following are from SP1..... ")
        self.step.genInfo("SP1 inbound lan pkts: %s" % detailInfo1['General']['Stats']['Inbound LAN pkts'])
        self.step.genInfo("SP1 outbound wan pkts: %s" % detailInfo1['General']['Stats']['Outbound WAN pkts'])  
        self.step.genInfo("SP1 outbound lan pkts: %s" % detailInfo1['General']['Stats']['Outbound LAN pkts'])
        self.step.genInfo("SP1 inbound wan pkts: %s" % detailInfo1['General']['Stats']['Inbound WAN pkts'])  
        self.step.genInfo(" Following are from SP2..... ")
        self.step.genInfo("SP2 inbound lan pkts: %s" % detailInfo2['General']['Stats']['Inbound LAN pkts'])
        self.step.genInfo("SP2 outbound wan pkts: %s" % detailInfo2['General']['Stats']['Outbound WAN pkts'])  
        self.step.genInfo("SP2 outbound lan pkts: %s" % detailInfo2['General']['Stats']['Outbound LAN pkts'])
        self.step.genInfo("SP2 inbound wan pkts: %s" % detailInfo2['General']['Stats']['Inbound WAN pkts'])       

        self.sp1WanOut1 = detailInfo1['General']['Stats']['Outbound WAN pkts']
        self.sp1WanIn1 = detailInfo1['General']['Stats']['Inbound WAN pkts']
        self.sp1LanOut1 = detailInfo1['General']['Stats']['Outbound LAN pkts']
        self.sp1LanIn1 = detailInfo1['General']['Stats']['Inbound LAN pkts']
        
        self.sp2WanOut1 = detailInfo2['General']['Stats']['Outbound WAN pkts']
        self.sp2WanIn1 = detailInfo2['General']['Stats']['Inbound WAN pkts']
        self.sp2LanOut1 = detailInfo2['General']['Stats']['Outbound LAN pkts']
        self.sp2LanIn1 = detailInfo2['General']['Stats']['Inbound LAN pkts']

        if self.sp1WanOut1 == self.sp2WanIn1:
            result1 = 1
            self.step.genInfo(" The first 60 seconds, same amount traffic out and in.") 
        elif self.sp1WanOut1 > self.sp2WanIn1:
            d1 = int(self.sp1WanOut1) - int(self.sp2WanIn1)
            result1 = 2
            self.step.genInfo(" The first 60 seconds, SP1 wan out more %s packets than SP2 wan in." % d1)
        elif self.sp1WanOut1 < self.sp2WanIn1:   
            rd1 = int(self.sp2WanIn1) - int(self.sp1WanOut1)
            result1 = 3  
            self.step.genInfo(" The first 60 seconds, SP2 wan in out more %s packets than SP1 wan out." % rd1) 

        
        
        # The 2nd 60 seconds.
        self.step.genInfo(" Waite traffic going for 60 seconds ...the 2nd wait after VR10 gig 2 interface admin down.")
        time.sleep(60)        
        
        max11, seq11 = self.flowthings.latest_FlowID_by_SP(RestURL.FLOWS_S1 % (self.tga1_eth1, self.tgb1_eth1), self.sps[0], self.spip1)
        detailInfo1 = self.flowthings.flow_details_by_SP(max11, seq11, self.sps[0], self.spip1)
        self.step.genInfo(json.dumps(detailInfo1, indent=4))
       
                
        max21, seq21 = self.flowthings.latest_FlowID_by_SP(RestURL.FLOWS_S1 % (self.tga1_eth1, self.tgb1_eth1), self.sps[1], self.spip2)
        detailInfo2 = self.flowthings.flow_details_by_SP(max21, seq21, self.sps[1], self.spip2)
        self.step.genInfo(json.dumps(detailInfo2, indent=4))   

        self.step.genInfo(" Following are from SP1..... ")
        self.step.genInfo("SP1 inbound lan pkts: %s" % detailInfo1['General']['Stats']['Inbound LAN pkts'])
        self.step.genInfo("SP1 outbound wan pkts: %s" % detailInfo1['General']['Stats']['Outbound WAN pkts'])  
        self.step.genInfo("SP1 outbound lan pkts: %s" % detailInfo1['General']['Stats']['Outbound LAN pkts'])
        self.step.genInfo("SP1 inbound wan pkts: %s" % detailInfo1['General']['Stats']['Inbound WAN pkts'])  
        self.step.genInfo(" Following are from SP2..... ")
        self.step.genInfo("SP2 inbound lan pkts: %s" % detailInfo2['General']['Stats']['Inbound LAN pkts'])
        self.step.genInfo("SP2 outbound wan pkts: %s" % detailInfo2['General']['Stats']['Outbound WAN pkts'])  
        self.step.genInfo("SP2 outbound lan pkts: %s" % detailInfo2['General']['Stats']['Outbound LAN pkts'])
        self.step.genInfo("SP2 inbound wan pkts: %s" % detailInfo2['General']['Stats']['Inbound WAN pkts'])       

        self.sp1WanOut2 = detailInfo1['General']['Stats']['Outbound WAN pkts']
        self.sp1WanIn2 = detailInfo1['General']['Stats']['Inbound WAN pkts']
        self.sp1LanOut2 = detailInfo1['General']['Stats']['Outbound LAN pkts']
        self.sp1LanIn2 = detailInfo1['General']['Stats']['Inbound LAN pkts']        
        
        self.sp2WanOut2 = detailInfo2['General']['Stats']['Outbound WAN pkts']
        self.sp2WanIn2 = detailInfo2['General']['Stats']['Inbound WAN pkts']
        self.sp2LanOut2 = detailInfo2['General']['Stats']['Outbound LAN pkts']
        self.sp2LanIn2 = detailInfo2['General']['Stats']['Inbound LAN pkts']

        
        
        self.step.genInfo("self.sp1WanOut2: %s" % self.sp1WanOut2)
        self.step.genInfo("self.sp2WanIn2: %s" % self.sp2WanIn2)
        if self.sp1WanOut2 == self.sp2WanIn2:
            result2 = 1
            self.step.genInfo(" The 2nd 60 seconds, same amount traffic out and in.")
        elif self.sp1WanOut2 > self.sp2WanIn2:
            d2 = int(self.sp1WanOut2) - int(self.sp2WanIn2)
            result2 = 2
            self.step.genInfo(" The 2nd 60 seconds, SP1 wan out more %s packets than SP2 wan in." % d2)
        elif self.sp2WanIn2 > self.sp1WanOut2:
            rd2 = int(self.sp2WanIn2) - int(self.sp1WanOut2)  
            result2 = 3
            self.step.genInfo(" The 2nd 60 seconds, SP2 wan in more %s packets than SP1 wan out." % rd2)
                

        # Admin up on VR10 interface
        self.step.genStep(" VR10 gig 2 interface down. ")
        lst1 = ['config t', 'interface gig 2 ', 'no shutdown']
        for x in lst1:
            self.vrs[0]['vr_sess'].execute(x)
            
            
        # Check route is still in SP2
        self.check_SP_has_route()   
        # Check SP1 has the route
        self.CHECK_SP1_HAS_Route()
        
        
        self.step.genStep(" Get another traffic flow count after VR10 gig 2 interface up. ")
        max12, seq12 = self.flowthings.latest_FlowID_by_SP(RestURL.FLOWS_S1 % (self.tga1_eth1, self.tgb1_eth1), self.sps[0], self.spip1)
        detailInfo1 = self.flowthings.flow_details_by_SP(max12, seq12, self.sps[0], self.spip1)
        self.step.genInfo(json.dumps(detailInfo1, indent=4))
       
                
        max22, seq22 = self.flowthings.latest_FlowID_by_SP(RestURL.FLOWS_S1 % (self.tga1_eth1, self.tgb1_eth1), self.sps[1], self.spip2)
        detailInfo2 = self.flowthings.flow_details_by_SP(max22, seq22, self.sps[1], self.spip2)
        self.step.genInfo(json.dumps(detailInfo2, indent=4))   

        self.step.genInfo(" Following are from SP1..... ")
        self.step.genInfo("SP1 inbound lan pkts: %s" % detailInfo1['General']['Stats']['Inbound LAN pkts'])
        self.step.genInfo("SP1 outbound wan pkts: %s" % detailInfo1['General']['Stats']['Outbound WAN pkts'])  
        self.step.genInfo("SP1 outbound lan pkts: %s" % detailInfo1['General']['Stats']['Outbound LAN pkts'])
        self.step.genInfo("SP1 inbound wan pkts: %s" % detailInfo1['General']['Stats']['Inbound WAN pkts'])  
        self.step.genInfo(" Following are from SP2..... ")
        self.step.genInfo("SP2 inbound lan pkts: %s" % detailInfo2['General']['Stats']['Inbound LAN pkts'])
        self.step.genInfo("SP2 outbound wan pkts: %s" % detailInfo2['General']['Stats']['Outbound WAN pkts'])  
        self.step.genInfo("SP2 outbound lan pkts: %s" % detailInfo2['General']['Stats']['Outbound LAN pkts'])
        self.step.genInfo("SP2 inbound wan pkts: %s" % detailInfo2['General']['Stats']['Inbound WAN pkts'])       

        self.sp1WanOut3 = detailInfo1['General']['Stats']['Outbound WAN pkts']
        self.sp1WanIn3 = detailInfo1['General']['Stats']['Inbound WAN pkts']
        self.sp1LanOut3 = detailInfo1['General']['Stats']['Outbound LAN pkts']
        self.sp1LanIn3 = detailInfo1['General']['Stats']['Inbound LAN pkts']        
        
        self.sp2WanOut3 = detailInfo2['General']['Stats']['Outbound WAN pkts']
        self.sp2WanIn3 = detailInfo2['General']['Stats']['Inbound WAN pkts']
        self.sp2LanOut3 = detailInfo2['General']['Stats']['Outbound LAN pkts']
        self.sp2LanIn3 = detailInfo2['General']['Stats']['Inbound LAN pkts']


        if self.sp1WanOut3 == self.sp2WanIn3:
            result3 = 1
            self.step.genInfo(" The 3rd 60 seconds, same amount traffic out and in.")
        elif self.sp1WanOut3 > self.sp2WanIn3:
            d3 = int(self.sp1WanOut3) - int(self.sp2WanIn3)
            result3 = 2
            self.step.genInfo(" The 3rd 60 seconds, SP1 wan out more %s packets than SP2 wan in." % d3)
        elif self.sp2WanIn3 > self.sp1WanOut3:
            rd3 = int(self.sp2WanIn3) - int(self.sp1WanOut3)  
            result3 = 3
            self.step.genInfo(" The 3rd 60 seconds, SP2 wan in more %s packets than SP1 wan out." % rd3)
        
        
        self.tgs[0]['tgsess'].execute("killall -9 ping")
        
        
        self.step.genInfo("  self.sp1WanOut1 : %s " % self.sp1WanOut1)   
        self.step.genInfo("  self.sp2WanIn1 : %s " % self.sp2WanIn1)
        
        self.step.genInfo("  self.sp2WanOut1 : %s " % self.sp2WanOut1)   
        self.step.genInfo("  self.sp1WanIn1 : %s " % self.sp1WanIn1)

        self.step.genInfo(" ==================================================== ")        
        
        self.step.genInfo("  self.sp1WanOut2 : %s " % self.sp1WanOut2)
        self.step.genInfo("  self.sp2WanIn2 : %s " % self.sp2WanIn2)
        
        self.step.genInfo("  self.sp2WanOut2 : %s " % self.sp2WanOut2)   
        self.step.genInfo("  self.sp1WanIn2 : %s " % self.sp1WanIn2)        
        
        self.step.genInfo(" ==================================================== ")   
                
        self.step.genInfo("  self.sp1WanOut3 : %s " % self.sp1WanOut3)
        self.step.genInfo("  self.sp2WanIn3 : %s " % self.sp2WanIn3)        
        
        self.step.genInfo("  self.sp2WanOut3 : %s " % self.sp2WanOut3)   
        self.step.genInfo("  self.sp1WanIn3 : %s " % self.sp1WanIn3)             


        if result1 == 1:
            self.step.genInfo(" The first 60 seconds, same amount traffic out and in.") 
        elif result1 == 2:
            self.step.genInfo(" The first 60 seconds, SP1 wan out more %s packets than SP2 wan in." % d1)
            if d1 > 4:
                self.step.genInfo(" The first 60 seconds, SP1 wan out more %s packets than SP2 wan in." % d1)
                raise AssertionError(" The first 60 seconds, SP1 wan out more %s packets than SP2 wan in." % d1)
        elif result1 == 3:
            self.step.genInfo(" The first 60 seconds, SP2 wan in has %s more packets than SP1 wan out." % rd1) 
            
            
            
            
        if result2 == 1:
            self.step.genInfo(" The 2nd 60 seconds, same amount traffic out and in.")
        elif result2 == 2:
            self.step.genInfo(" The 2nd 60 seconds, SP1 wan out more %s packets than SP2 wan in." % d2)
            if d2 > 4:
                self.step.genInfo("The 2nd 60 seconds, SP1 wan out more %s packets than SP2 wan in." % d2)
                raise AssertionError("The 2nd 60 seconds, SP1 wan out more %s packets than SP2 wan in." % d2)            
        elif result2== 3:
            self.step.genInfo(" The 2nd 60 seconds, SP2 wan in has %s more packets than SP1 wan out." % rd2)      


        if result3 == 1:
            self.step.genInfo(" The 3rd 60 seconds, same amount traffic out and in.")
        elif result3 == 2:
            self.step.genInfo(" The 3rd 60 seconds, SP1 wan out more %s packets than SP2 wan in." % d3)
            if d3 > 4:
                self.step.genInfo("The 3rd 60 seconds, SP1 wan out more %s packets than SP2 wan in." % d3)
                raise AssertionError("The 3rd 60 seconds, SP1 wan out more %s packets than SP2 wan in." % d3)            
        elif result3 == 3:
            self.step.genInfo(" The 3rd 60 seconds, SP2 wan in has %s more packets than SP1 wan out." % rd3)              
        
                


        
        
        
        
        
        


                
                
        
        


