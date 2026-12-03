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
    pytest.mark.systemtest_vxoa_bgp_graceful_restart,
    pytest.mark.bgpGR_common,
    pytest.mark.test_ipv4_BGP_GracefulRestart_enable_reboot_master_maxRestart_3600,
    pytest.mark.skip()
]

class Test_ipv4_BGP_GracefulRestart_enable_reboot_master_maxRestart_3600(SystemVxoaBGPGracefulRestart, TestCase):
    """
    VXOA-: This is 3600
    author: cchao
    """
    def init(self):
        self.step = StepGenerator(self.__class__.__doc__)
        self.drive_data = LoadDriveData.getDriveData(os.path.dirname(__file__)+"/drivedata.csv")
        #self.step.genInfo(" TestCase: ospf_tunnel_remtLearn_advertizeOut_Metric_ChkNoTagRoute.py " )
        self.step.genInfo(" BGPGR enable with max_restart is 3600, stale_path is 3600, same config on cisco router, reboot master and backup, check route withdraw from SP2 more than 3600." )
        self.step.genInfo(" Route does withdraw from SP1 when SP2 mark route down after bgp session destroy." )
        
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


        
    def test_ipv4_BGP_GracefulRestart_enable_reboot_master_maxRestart_3600(self): 
        #self.systemVxoaBGPGracefulRestartTemp()
        d1 = d2 = d3 = d4 = d5 = 0
        rd1 = rd2 = rd3 = rd4 =rd5 = 0        

        #Enable BGP Graceful Restart in ECVB
        #self.step.genStep(" Default value for max-restart-time to 120 and stale-path-time to 150. ")
        #self.ospfc=['bgp graceful-restart enable', 'bgp graceful-restart stale-path-time 150', 'bgp graceful-restart max-restart-time 120']
        #self.sp2.config_SP_OSPF(self.ospfc)
        #self.sp2.Check_BGP_GracefulRestart_status('Yes')
        
        self.step.genInfo("Config eBGP peer in SP2 and verify the eBGP peer is established.")
        self.ospfc=['bgp disable', 'ospf disable', 'bgp asn 100', 'bgp neighbor %s remote-as 1000 branch' % self.crouter_vrrp_ip, 'bgp enable', 'system auto-subnet bgp-redistribute enable']
        self.sp2.config_SP_OSPF(self.ospfc)   
        self.step.genStep("Verify SP2, VRB10 eBGP is established ")     
        bgpup=self.sp2.ChkBGPState(self.crouter_vrrp_ip)
        if bgpup == 1:
            self.step.genInfo(' == SP2 ebgp with VRB10 is UP.')
        else:
            self.step.genInfo('== SP2 ebgp with VRB10 is NOT up. ==')
        
        
        
        
        self.step.genStep(" UI to change max-restart-time to 3600 and stale-path-time to 3600. ")
        subnet_data = {
            "graceful_restart_en": 'true',
            "asn": 100,
            "enable": 'true',
            "max_restart_time": 3600,
            "stale_path_time": 3600,
            "rtr_id": (lab_credentials.get('ip_1393'))
        }        
        
        val2 = appliancePost(RestURL.BGP_CONFIG, subnet_data, other_app='yes')
        self.step.genInfo(val2)
        
        self.step.genStep(" Check max_restart_time is 3600. ")
        val1 = self.flowthings.BGP_configPage_by_SP(RestURL.BGP_CONFIG, self.sps[1], self.spip2)
        self.step.genInfo(json.dumps(val1, indent=4))
      
        if val1["max_restart_time"] == 3600:
            self.step.genInfo(" The new max_restart_time %s is set correctly by REST api" % val1["max_restart_time"])
        else:
            raise AssertionError(" The new max_restart_time %s is not set correctly by REST api" % val1["max_restart_time"])    
        
            
        self.step.genStep(" Change VR10 max_restart_time to 3600, stale_path_time to 3600." )
        #r1 = self.vrs[0]['vr_sess'].execute("show version")
        #self.step.genInfo(r1)
        
        vrcli = ["config t", "router bgp 1000", "bgp graceful-restart restart-time 3600", "bgp graceful-restart stalepath-time 3600", "exit", "exit"]
        for x in vrcli:
            r10 = self.vrs[0]['vr_sess'].execute(x, timeout=120)
            self.step.genInfo(r10)
            
        

        self.step.genStep(" Change VR11 max_restart_time to 3600, stale_path_time to 3600." )        
        vrcliVR11 = ["config t", "router bgp 1000", "bgp graceful-restart restart-time 3600", "bgp graceful-restart stalepath-time 3600", "exit", "exit"]
        for x in vrcliVR11:
            r11 = self.vrs[1]['vr_sess'].execute(x, timeout=120)
            self.step.genInfo(r11)

            
        self.step.genStep(" Reset BGP to re-established because Graceful Restart value change . ")        
        self.Reset_BGP()
        self.sp2.Check_BGP_GracefulRestart_status('Yes')            
            
            
            
        # Check SP2 have the bgp route.         
        self.check_SP_has_route()                
        # Check SP1 has the route
        self.CHECK_SP1_HAS_Route()            
        
        # reboot VR10. 
        self.step.genStep(" Reboot VR10 the vrrp master and reboot VR11. ")
        self.Reboot_VR_master()
        self.Reboot_VR_backup()   
        self.step.genInfo(" Wait 30 seconds for VR10 and VR11 to real reboot. ")
        time.sleep(30)            
        
        self.step.genStep(" Start counting max_restart_time ....... ")
        startT = time.time()
        endTsp1 = endT = 0

        
        z=0
        while z < 2000:
            time.sleep(2)
            flag2 = self.sp2.Show_Subnet_Dump(self.crouterVRRPtoTG_with_zero)
            self.step.genInfo(flag2)
            if flag2 == 0:
                self.step.genInfo(" Not find %s in SP2 subnet route table " % self.crouterVRRPtoTG_with_zero)
                self.step.genStep(" Stop counting max_restart_time for SP2 ....... ")
                self.step.genStep(" Value z: %s " % z)
                endT = time.time()
                z = 9000              
            else:
                self.step.genInfo(" Found %s in SP2 subnet route table " % self.crouterVRRPtoTG_with_zero)      
                self.step.genInfo('z value: %s' % z)
                z = z+1
                    
                            
     
        if endT != 0:    
            howlongsp2 = endT - startT
            self.step.genInfo(" Elapse time of SP2 remove the route: %s" % howlongsp2)
            raise AssertionError(" Route should not be removed less than 3600 seconds in SP2. ")
        else:
            self.step.genInfo(" SP2  keeps this route longer than 3600 seconds, do not know exactlly how long. ")
                        
        
 
    def tearDown(self):
        #self.__check_pings
        #self.__cleanup_Overlay
        #self.ospfc=['no system router rtr4 ip %s label' % self.sp2_wan0]
        #self.sp2.config_SP_OSPF(self.ospfc)
        #self.ospfc=['no system router rtr4 ip %s label' % self.sp1_wan0]
        #self.sp1.config_SP_OSPF(self.ospfc)
        #self.ospfc=['no system router rtr5 ip %s label' % self.sp1_wan1]
        #self.sp1.config_SP_OSPF(self.ospfc)
        pass
               
        #self.ospfc=['no bgp graceful-restart enable', 'no bgp asn 1000', 'no bgp neighbor %s ' % self.crouter_vrrp_ip, 'bgp disable']
        #self.sp2.config_SP_OSPF(self.ospfc)
        
        #clearAllVRInfo(self.vrs)
        #self.spsessions[0].close()
        #self.spsessions[1].close()    


                

