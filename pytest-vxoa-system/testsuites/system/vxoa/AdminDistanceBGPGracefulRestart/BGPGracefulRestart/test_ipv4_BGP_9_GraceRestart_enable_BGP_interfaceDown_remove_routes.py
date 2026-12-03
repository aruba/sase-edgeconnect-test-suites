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
    pytest.mark.ebgpGRremoveRoutes2,
    pytest.mark.BGPGRGp1,
    pytest.mark.fromfirstGroup
]

class Test_ipv4_BGP_GracefulRestart_enable_BGP_interfaceDown_remove_routes(SystemVxoaBGPGracefulRestart, TestCase):
    """
    VXOA-: 
    author: cchao
    """
    def init(self):
        self.step = StepGenerator(self.__class__.__doc__)
        self.drive_data = LoadDriveData.getDriveData(os.path.dirname(__file__)+"/drivedata.csv")
        #self.step.genInfo(" TestCase: ospf_tunnel_remtLearn_advertizeOut_Metric_ChkNoTagRoute.py " )
        self.step.genInfo(" SP2 bgp with VR10, VR11 vrrp vip 10.21.70.254. Admin down on SP2 bgp. Admin down SP2 Lan0 interface. 10.21.71/24 route removes from SP2 immediately." )
        #self.step.genInfo(" Config SP1 static route to destination. Now SP1 has one local static to destination and one remote static to destination." )
 
        #self.crouter_vrrp_ip = '<redacted-ip>'
        #self.crouter_vrrp_ip_to_tg = '<redacted-ip>'
        
        #self.crouterVRRPIP, self.crouterVRRPIP_zero = self.sp1.SPNetwork(self.crouter_vrrp_ip)
        #self.crouterVRRPIP_with_zero =  self.crouterVRRPIP_zero + '/24'  

        #self.crouterVRRPtoTG, self.crouterVRRPtoTG_zero = self.sp1.SPNetwork(self.crouter_vrrp_ip_to_tg)
        #self.crouterVRRPtoTG_with_zero =  self.crouterVRRPtoTG_zero + '/24'  


        
    def test_ipv4_BGP_GracefulRestart_enable_BGP_interfaceDown_remove_routes(self): 
        self.systemVxoaBGPGracefulRestartTemp()
        # Check SP2 has the route
        #self.check_SP_has_route()   --Duplicated with systemVxoaBGPGracefulRestartTemp()

        # Check SP1 has the route        
        self.CHECK_SP1_HAS_Route()        
        
        # INterface down bgp in SP2    
        self.step.genStep(" SP2 lan0 interface down. ")        
        self.ospfc=['interface lan0 shutdown']
        self.sp2.config_SP_OSPF(self.ospfc) 
        #self.step.genInfo(" Waite 60 second and check bgp route is still in SP2.")
        
        # Check SP2 doesn't have the bgp route.        
        self.check_SP_has_NOroute_in_TestCase()
        # Check SP1 does not have this route any more
        self.CHECK_SP1_HAS_NOroute_in_TestCase()                
                
        self.ospfc=['no interface lan0 shutdown']
        self.sp2.config_SP_OSPF(self.ospfc)                 
                




        
     
        
        
