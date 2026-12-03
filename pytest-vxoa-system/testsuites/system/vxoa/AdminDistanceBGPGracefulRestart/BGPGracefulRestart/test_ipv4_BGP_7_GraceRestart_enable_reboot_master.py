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
    pytest.mark.test_ipv4_BGP_GracefulRestart_enable_reboot_master,
    pytest.mark.BGPGRGp1,
    pytest.mark.fromfirstGroup
]

class Test_ipv4_BGP_GracefulRestart_enable_reboot_master(SystemVxoaBGPGracefulRestart, TestCase):
    """
    VXOA-: 
    author: cchao
    """
    def init(self):
        self.step = StepGenerator(self.__class__.__doc__)
        self.drive_data = LoadDriveData.getDriveData(os.path.dirname(__file__)+"/drivedata.csv")
        #self.step.genInfo(" TestCase: ospf_tunnel_remtLearn_advertizeOut_Metric_ChkNoTagRoute.py " )
        self.step.genInfo(" SP2 bgp with vrrp ip 10.21.70.254. VR10, VR11 is vrrp configed with vip 10.21.70.254. Reboot VR10 the master, SP2 bgp will break for about 2 minutes and re-establish with VR11." )
        #self.step.genInfo(" Config SP1 static route to destination. Now SP1 has one local static to destination and one remote static to destination." )
        #self.appliance_vrrp_ip = ' <redacted-ip>'
        #self.crouter_vrrp_ip = '<redacted-ip>'
        #self.crouter_vrrp_ip_to_tg = '<redacted-ip>'
        
        #self.crouterVRRPIP, self.crouterVRRPIP_zero = self.sp1.SPNetwork(self.crouter_vrrp_ip)
        #self.crouterVRRPIP_with_zero =  self.crouterVRRPIP_zero + '/24'  

        #self.crouterVRRPtoTG, self.crouterVRRPtoTG_zero = self.sp1.SPNetwork(self.crouter_vrrp_ip_to_tg)
        #self.crouterVRRPtoTG_with_zero =  self.crouterVRRPtoTG_zero + '/24'  


        
    def test_ipv4_BGP_GracefulRestart_enable_reboot_master(self): 
        self.systemVxoaBGPGracefulRestartTemp()

        #Enable BGP Graceful Restart in ECVB
        #self.ospfc=['bgp graceful-restart enable']
        #self.sp2.config_SP_OSPF(self.ospfc)
        #self.sp2.Check_BGP_GracefulRestart_status('Yes')

        # Check SP2 have the bgp route.         
        self.check_SP_has_route()                
        # Check SP1 has the route
        self.CHECK_SP1_HAS_Route()           
        
        # Reboot VR10 the master of VRRP  
        self.step.genStep(" Reboot VR10 the vrrp master. ")
        self.Reboot_VR_master()    
        
        self.step.genStep(" Wait 60 seconds")
        time.sleep(60)
        # Check SP2 still have the bgp route.        
        self.check_SP_has_route()
                
                
                

