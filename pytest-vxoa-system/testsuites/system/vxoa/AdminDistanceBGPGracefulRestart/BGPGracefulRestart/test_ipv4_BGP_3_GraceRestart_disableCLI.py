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
    pytest.mark.BGPGRdisable1,
    pytest.mark.BGPGRGp1,
    pytest.mark.fromfirstGroup
]

class Test_ipv4_BGP_GracefulRestart_disable_CLI(SystemVxoaBGPGracefulRestart, TestCase):
    """
    VXOA-: 
    author: cchao
    """
    def init(self):
        self.step = StepGenerator(self.__class__.__doc__)
        self.drive_data = LoadDriveData.getDriveData(os.path.dirname(__file__)+"/drivedata.csv")
        #self.step.genInfo(" TestCase: ospf_tunnel_remtLearn_advertizeOut_Metric_ChkNoTagRoute.py " )
        self.step.genInfo(" SP2 bgp with vrrp ip 10.21.70.254. VR10, VR11 is vrrp configed with vip 10.21.70.254. Use cli to disable bgp graceful restart and check it is disabled." )
        #self.step.genInfo(" Config SP1 static route to destination. Now SP1 has one local static to destination and one remote static to destination." )
        
        #self.crouter_vrrp_ip = '<redacted-ip>'
        #self.crouter_vrrp_ip_to_tg = '<redacted-ip>'
        
        #self.crouterVRRPIP, self.crouterVRRPIP_zero = self.sp1.SPNetwork(self.crouter_vrrp_ip)
        #self.crouterVRRPIP_with_zero =  self.crouterVRRPIP_zero + '/24'  

        #self.crouterVRRPtoTG, self.crouterVRRPtoTG_zero = self.sp1.SPNetwork(self.crouter_vrrp_ip_to_tg)
        #self.crouterVRRPtoTG_with_zero =  self.crouterVRRPtoTG_zero + '/24'  


        
    def test_ipv4_BGP_GracefulRestart_disable_CLI(self): 
        # Clean up and config bgp and vrrp
        self.systemVxoaBGPGracefulRestartTemp()  
        self.step.genStep(" CLI to disable bgp graceful restart. ")
        self.ospfc=['no bgp graceful-restart enable']
        self.sp2.config_SP_OSPF(self.ospfc)  
        self.step.genStep(" Check bgp GR is disabled. ")        
        self.sp2.Check_BGP_GracefulRestart_status('No')
        # Check SP2 still have the bgp route. 
        self.step.genStep(" Check route is still in SP2. ")        
        self.check_SP_has_route()
    

                
                
        
        


