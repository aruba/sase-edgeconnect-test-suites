import lab_credentials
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
    pytest.mark.bgpGR_mini_regression,
    pytest.mark.systemtest_vxoa_bgp_graceful_restart,
    pytest.mark.trafficEndToEnd1,
    pytest.mark.traffic1,
    pytest.mark.newGROUPbgp
]

class Test_ipv4_BGP_GracefulRestart_enable_reboot_master_300_traffic_EndtoEnd(SystemVxoaBGPGracefulRestart, TestCase):
    """
    VXOA-: 
    author: cchao
    """
    def init(self):
        self.step = StepGenerator(self.__class__.__doc__)
        self.drive_data = LoadDriveData.getDriveData(os.path.dirname(__file__)+"/drivedata.csv")
        #self.step.genInfo(" TestCase: ospf_tunnel_remtLearn_advertizeOut_Metric_ChkNoTagRoute.py " )
        self.step.genInfo(" Max restart time is 300, reboot master, traffic going end to end at least 300 seconds." )
        #self.step.genInfo(" Config SP1 static route to destination. Now SP1 has one local static to destination and one remote static to destination." )
        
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


        
    def test_ipv4_BGP_GracefulRestart_enable_reboot_master_300_traffic_EndtoEnd(self): 
        self.systemVxoaBGPGracefulRestartTemp()

        #Enable BGP Graceful Restart in ECVB
        #self.step.genStep(" Default value for max-restart-time to 120 and stale-path-time to 150. ")
        #self.ospfc=['bgp graceful-restart enable', 'bgp graceful-restart stale-path-time 360', 'bgp graceful-restart max-restart-time 120']
        #self.sp2.config_SP_OSPF(self.ospfc)
        d1 = d2 = d3 = d4 = d5 = 0
        rd1 = rd2 = rd3 = rd4 =rd5 = 0

        
        self.step.genStep(" UI to change max-restart-time to 300 and stale-path-time to 360. ")
        subnet_data = {
            "graceful_restart_en": 'true',
            "asn": 100,
            "enable": 'true',
            "max_restart_time": 300,
            "stale_path_time": 360,
            "rtr_id": (lab_credentials.get('ip_1393'))
        }        
        
        val2 = appliancePost(RestURL.BGP_CONFIG, subnet_data, other_app='yes')
        self.step.genInfo(val2)
        
        val1 = self.flowthings.BGP_configPage_by_SP(RestURL.BGP_CONFIG, self.sps[1], self.spip2)
        self.step.genInfo(json.dumps(val1, indent=4))
        
        self.step.genStep(" Check max_restart_time is 300. ")
        if val1["max_restart_time"] == 300:
            self.step.genInfo(" The new max_restart_time %s is set correctly by REST api" % val1["max_restart_time"])
        else:
            raise AssertionError(" The new max_restart_time %s is not set correctly by REST api" % val1["max_restart_time"])    
        
        self.step.genStep(" Reset BGP to re-established because Graceful Restart value change . ")        
        self.Reset_BGP()
        self.sp2.Check_BGP_GracefulRestart_status('Yes')
       
        # Check SP2 have the bgp route.         
        self.check_SP_has_route()                
        # Check SP1 has the route
        self.CHECK_SP1_HAS_Route()
        
               
        
        # Reboot VR10 the master of VRRP  
        self.step.genStep(" Reboot VR10  ..... ")
        self.Reboot_VR_master() 
        self.step.genStep(" Traffic start going and wait 60 seconds. After 60 seconds, get the out and in packets numbers. \
        Repeat this step for 4 times.")
        
               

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
        self.step.genInfo(" Waite traffic going for 60 seconds ...the 2nd wait.")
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
        elif self.sp1WanOut2 < self.sp2WanIn2:            
            rd2 = int(self.sp2WanIn2) - int(self.sp1WanOut2)  
            result2 = 3
            self.step.genInfo(" The 2nd 60 seconds, SP2 wan in out more %s packets than SP1 wan out." % rd2)        
        
        
        
        
        # The 3rd 60 seconds.
        self.step.genInfo(" Waite traffic going for 60 seconds ...the 3rd wait.")
        time.sleep(60)        
        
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
        elif self.sp1WanOut3 < self.sp2WanIn3:            
            rd3 = int(self.sp2WanIn3) - int(self.sp1WanOut3)  
            result3 = 3
            self.step.genInfo(" The 3rd 60 seconds, SP2 wan in out more %s packets than SP1 wan out." % rd3)    


        
        # The 4th 60 seconds.
        self.step.genInfo(" Waite traffic going for 60 seconds ...the 4th wait.")
        time.sleep(60)        
        
        max13, seq13 = self.flowthings.latest_FlowID_by_SP(RestURL.FLOWS_S1 % (self.tga1_eth1, self.tgb1_eth1), self.sps[0], self.spip1)
        detailInfo1 = self.flowthings.flow_details_by_SP(max13, seq13, self.sps[0], self.spip1)
        self.step.genInfo(json.dumps(detailInfo1, indent=4))
       
                
        max23, seq23 = self.flowthings.latest_FlowID_by_SP(RestURL.FLOWS_S1 % (self.tga1_eth1, self.tgb1_eth1), self.sps[1], self.spip2)
        detailInfo2 = self.flowthings.flow_details_by_SP(max23, seq23, self.sps[1], self.spip2)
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

        self.sp1WanOut4 = detailInfo1['General']['Stats']['Outbound WAN pkts']
        self.sp1WanIn4 = detailInfo1['General']['Stats']['Inbound WAN pkts']
        self.sp1LanOut4 = detailInfo1['General']['Stats']['Outbound LAN pkts']
        self.sp1LanIn4 = detailInfo1['General']['Stats']['Inbound LAN pkts']        
        
        self.sp2WanOut4 = detailInfo2['General']['Stats']['Outbound WAN pkts']
        self.sp2WanIn4 = detailInfo2['General']['Stats']['Inbound WAN pkts']
        self.sp2LanOut4 = detailInfo2['General']['Stats']['Outbound LAN pkts']
        self.sp2LanIn4 = detailInfo2['General']['Stats']['Inbound LAN pkts']
        
        
        if self.sp1WanOut4 == self.sp2WanIn4:
            result4 = 1
            self.step.genInfo(" The 4th 60 seconds, same amount traffic out and in.")
        elif self.sp1WanOut4 > self.sp2WanIn4:
            d4 = int(self.sp1WanOut4) - int(self.sp2WanIn4)
            result4 = 2
            self.step.genInfo(" The 4th 60 seconds, SP1 wan out more %s packets than SP2 wan in." % d4)
        elif self.sp1WanOut4 < self.sp2WanIn4:            
            rd4 = int(self.sp2WanIn4) - int(self.sp1WanOut4)  
            result4 = 3
            self.step.genInfo(" The 4th 60 seconds, SP2 wan in out more %s packets than SP1 wan out." % rd4) 
        
        
               
        
        # The 5th 60 seconds.
        self.step.genInfo(" Waite traffic going for 60 seconds ...the 5th wait.")
        time.sleep(60)        
        
        max14, seq14 = self.flowthings.latest_FlowID_by_SP(RestURL.FLOWS_S1 % (self.tga1_eth1, self.tgb1_eth1), self.sps[0], self.spip1)
        detailInfo1 = self.flowthings.flow_details_by_SP(max14, seq14, self.sps[0], self.spip1)
        self.step.genInfo(json.dumps(detailInfo1, indent=4))
       
                
        max24, seq24 = self.flowthings.latest_FlowID_by_SP(RestURL.FLOWS_S1 % (self.tga1_eth1, self.tgb1_eth1), self.sps[1], self.spip2)
        detailInfo2 = self.flowthings.flow_details_by_SP(max24, seq24, self.sps[1], self.spip2)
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

        self.sp1WanOut5 = detailInfo1['General']['Stats']['Outbound WAN pkts']
        self.sp1WanIn5 = detailInfo1['General']['Stats']['Inbound WAN pkts']
        self.sp1LanOut5 = detailInfo1['General']['Stats']['Outbound LAN pkts']
        self.sp1LanIn5 = detailInfo1['General']['Stats']['Inbound LAN pkts']        
        
        self.sp2WanOut5 = detailInfo2['General']['Stats']['Outbound WAN pkts']
        self.sp2WanIn5 = detailInfo2['General']['Stats']['Inbound WAN pkts']
        self.sp2LanOut5 = detailInfo2['General']['Stats']['Outbound LAN pkts']
        self.sp2LanIn5 = detailInfo2['General']['Stats']['Inbound LAN pkts']

 
        if self.sp1WanOut5 == self.sp2WanIn5:
            result5 = 1
            self.step.genInfo(" The 5th 60 seconds, same amount traffic out and in.")
        elif self.sp1WanOut5 > self.sp2WanIn5:
            d4 = int(self.sp1WanOut5) - int(self.sp2WanIn5)
            result5 = 2
            self.step.genInfo(" The 5th 60 seconds, SP1 wan out more %s packets than SP2 wan in." % d5)
        elif self.sp1WanOut5 < self.sp2WanIn5:            
            rd5 = int(self.sp2WanIn5) - int(self.sp1WanOut5)  
            result5 = 3
            self.step.genInfo(" The 5th 60 seconds, SP2 wan in out more %s packets than SP1 wan out." % rd5) 

 
        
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
        
        self.step.genInfo(" ==================================================== ")   
                
        self.step.genInfo("  self.sp1WanOut4 : %s " % self.sp1WanOut4)
        self.step.genInfo("  self.sp2WanIn4 : %s " % self.sp2WanIn4)        
        
        self.step.genInfo("  self.sp2WanOut4 : %s " % self.sp2WanOut4)   
        self.step.genInfo("  self.sp1WanIn4 : %s " % self.sp1WanIn4)              
        
        self.step.genInfo(" ==================================================== ")   
                
        self.step.genInfo("  self.sp1WanOut5 : %s " % self.sp1WanOut4)
        self.step.genInfo("  self.sp2WanIn5 : %s " % self.sp2WanIn4)        
        
        self.step.genInfo("  self.sp2WanOut5 : %s " % self.sp2WanOut4)   
        self.step.genInfo("  self.sp1WanIn5 : %s " % self.sp1WanIn4)      



        #self.tgs[0]['tgsess'].execute("killall -9 ping")
        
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



        if result4 == 1:
            self.step.genInfo(" The 4th 60 seconds, same amount traffic out and in.")
        elif result4 == 2:
            self.step.genInfo(" The 4th 60 seconds, SP1 wan out more %s packets than SP2 wan in." % d4)
            if d4 > 4:
                self.step.genInfo("The 4th 60 seconds, SP1 wan out more %s packets than SP2 wan in." % d4)
                raise AssertionError("The 4th 60 seconds, SP1 wan out more %s packets than SP2 wan in." % d4)            
        elif result4 == 3:
            self.step.genInfo(" The 4th 60 seconds, SP2 wan in has %s more packets than SP1 wan out." % rd4)  

 
        if result5 == 1:
            self.step.genInfo(" The 5th 60 seconds, same amount traffic out and in.")
        elif result5 == 2:
            self.step.genInfo(" The 5th 60 seconds, SP1 wan out more %s packets than SP2 wan in." % d5)
            if d5 > 4:
                self.step.genInfo("The 5th 60 seconds, SP1 wan out more %s packets than SP2 wan in." % d5)
                raise AssertionError("The 5th 60 seconds, SP1 wan out more %s packets than SP2 wan in." % d5)            
        elif result5 == 3:
            self.step.genInfo(" The 5th 60 seconds, SP2 wan in has %s more packets than SP1 wan out." % rd5)  

        
        self.Reboot_VR_backup()
        time.sleep(300)
        
        
        
    def tearDown(self):
        '''
        self.__check_pings
        self.__cleanup_Overlay
        self.ospfc=['no system router rtr4 ip %s label' % self.sp2_wan0]
        self.sp2.config_SP_OSPF(self.ospfc)
        self.ospfc=['no system router rtr4 ip %s label' % self.sp1_wan0]
        self.sp1.config_SP_OSPF(self.ospfc)
        self.ospfc=['no system router rtr5 ip %s label' % self.sp1_wan1]
        self.sp1.config_SP_OSPF(self.ospfc)
        
        vrc4=['config t', 'no router bgp 1000']
        for x in vrc4:
            self.vrs[0]['vr_sess'].execute(x)
            
        vrc5=['config t', 'no router bgp 1000']
        for x in vrc5:
            self.vrs[1]['vr_sess'].execute(x)
                
        self.ospfc=['no bgp graceful-restart enable', 'no bgp asn 100', 'no bgp 1000', 'no bgp neighbor %s ' % self.crouter_vrrp_ip, 'bgp disable']
        self.sp2.config_SP_OSPF(self.ospfc)
        '''
        clearAllVRInfo(self.vrs)
        self.spsessions[0].close()
        self.spsessions[1].close()        
        
        
        


