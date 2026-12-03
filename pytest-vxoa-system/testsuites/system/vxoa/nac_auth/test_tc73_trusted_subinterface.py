import pytest
import time

from api.common.apmgm_dependency import *
from api.common.temp_dependency import *

pytestmark = [
    pytest.mark.nac_auth,
    pytest.mark.nac_mac_auth,
    pytest.mark.nac_auth_mini_reg,
    pytest.mark.test_tc73_trusted_subinterface
]
class TestTC73TrustedSubinterface(SystemVxoaNACAuthTemp, TestCase):
    """
            VXOA-76753: Auth Type - mac: Verify that valid station is authenticated
                        and sdwan/internet/self-gen/self-destined packets are allowed
                        + vlan intf + segmentation disabled
            author: rbaranwal
            Test Steps:
                1. Add sub-interface to lan interface of appliance
                2. Configure VLAN on TG
                3. Configure MAC Auth on appliance for subinterface configured.
                2. Send ping traffic to remote TG/Clearpass
                3. Verify nac station is authenticated
                4. Verify flows on orch.
                5. Abort ping traffic
                6. Verify self-destined traffic is allowed
                7. Verify self-generated traffic is allowed
            Topology:

            Supported VXOA version: 9.5.4+
            Feature: NAC Authentication
            Keyword: NAC Authentication
            Category/Group: NAC Authentication
        """

    def init(self):
        pass

    def test_tc73_trusted_subinterface(self):
        self.step.genStep("Adding sub-interface to lan interface of appliance")
        self.add_sub_interface(self.sp1, self.sub_int_1_int, self.sub_int_1_ip,
                               vlan=self.sub_int_1_vlan, wanNexthop=None, lanSide=True)
        self.configureVlanOnTG(self.tg_client1, self.tg_vlan_int_1_vlan, self.tg_vlan_int_1_int,
                               self.tg_vlan_int_1_ip, self.tg_vlan_int_1_gw, dst_net=self.tg_vlan_int_1_route)
        self.configure_mac_auth(self.sp1)
        self.sendPingTraffic(self.tg_client1, self.remote_dst_ip)
        time.sleep(60)
        expected_flow_details = [
            {'section': 'General',
             'sub_section': 'Route',
             'flow_field': 'Tx Action',
             'value': 'to_SQA-AUTO9-ECVC_Default'
             }
        ]
        assert_true(self.verifyFlowDetail(src_ip=self.tg_vlan_int_1_ip, dst_ip=self.remote_dst_ip,
                                          sp=self.sp1, port=0, multiple_details=True,
                                          expected_flow_details=expected_flow_details))
        self.remove_nac_config(self.sp1)
        self.abortPingTraffic(self.tg_client1)
        self.clear_nac_stations(self.sp1, self.nac_interfaces[0])

        self.configure_dot1x_auth(self.sp1)
        self.sendPingTraffic(self.tg_client1, self.remote_dst_ip)
        time.sleep(60)
        expected_flow_details = [
            {'section': 'General',
             'sub_section': 'Route',
             'flow_field': 'Tx Action',
             'value': 'to_SQA-AUTO9-ECVC_Default'
             }
        ]
        assert_true(self.verifyFlowDetail(src_ip=self.tg_vlan_int_1_ip, dst_ip=self.remote_dst_ip,
                                          sp=self.sp1, port=0, multiple_details=True,
                                          expected_flow_details=expected_flow_details))

    def tearDown(self):
        self.remove_nac_config(self.sp1)
        self.abortPingTraffic(self.tg_client1)
        self.del_sub_interface(self.sp1, self.sub_int_1_int, self.sub_int_1_ip, vlan=self.sub_int_1_vlan)
        self.remove_interface_from_nac_config(self.sp1, self.sub_int_1_subint)
        self.removeVlanOnTG(self.tg_client1, self.tg_vlan_int_1_vlan, self.tg_vlan_int_1_int, self.tg_vlan_int_1_ip)
        self.tg_client1['tgsess'].execute("route add -net %s gw %s" % (self.tg_route_subnet_gws[0], self.tg_route_subnet_gws[1]))
        self.clear_nac_stations(self.sp1, self.nac_interfaces[0])