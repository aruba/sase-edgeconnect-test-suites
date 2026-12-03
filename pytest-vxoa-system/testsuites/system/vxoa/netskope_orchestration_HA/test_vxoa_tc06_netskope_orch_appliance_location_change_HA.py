import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *


pytestmark = [
    pytest.mark.systemtest_netskope_orch_HA,
    pytest.mark.test_vxoa_tc06_netskope_orch_appliance_location_change_HA
]
class test_vxoa_tc06_netskope_orch_appliance_location_change_HA(SystemNetskopeOrchTemp, TestCase):
    """
    Verify New POP Id Discovered after Netskope Appliance Location Change. with HA
    author: Nithya Veluswamy
    Category/group: Cloud Services
    Feature: Netskope Orchestration
    Supported version: 9.3.x.x +

    STEPS:

    1. Get the The Discovered POP IPs with HA
    2. Configure Netskope Interface Labels Primary - LTE , Secondary - INET1 & Backup - INET2.
    3. Send Traffic from TGA2 to Internet.
    4. Verify if the Traffic has Expected Flow Details.
    5. Change Appliance Location to'Lower Hut, ,Wellington Region,CA,5010,NZ'
    6. Get the Newly Discovered POP IPs.
    7. Verify if the Newly Discovered POP IPs is different from Initially Discovered POP IPs.
    8. Send Traffic from TGA2 to Internet.
    9. Verify if the Traffic has Expected Flow Details.

    """
    def test_tc06_netskope_orch_appliance_location_change(self):

        self.netskope_set_appliance_location(sp=self.sps[0], address=self.app_location[0],
                                             city=self.app_location[1], state=self.app_location[
                2], zipcode=self.app_location[3], country=self.app_location[4])
        self.netskope_set_appliance_location(sp=self.sps[1], address=self.app_location[0],
                                             city=self.app_location[1], state=self.app_location[
                2], zipcode=self.app_location[3], country=self.app_location[4])

        time.sleep(300)

        self.step.genStep("######### Get The Initially Discovered POP IPs #############")
        disc_ips1 = self.get_discovered_netskope_ips(appliances=self.HA_apps, expected=True)
        self.step.genStep("The Initially Discovered POP IPs are %s" % disc_ips1)

        self.step.genStep("########## Configure Netskope Interface Labels Primary - LTE , "
                          "Secondary - INET1 & Backup - INET2 ############### ")
        self.configure_netskope(primary_labels=self.netskope_primary_labels,
                                secondary_labels=self.netskope_secondary_labels,
                                backup_labels=self.netskope_backup_labels)
        expected_tunnel1 = "ThirdParty_Netskope_" + self.netskope_primary_labels[0] + "_Primary_N1"
        expected_flow_details1 = [
            {'section': 'General',
             'sub_section': 'Route',
             'flow_field': 'WAN routing',
             'value': expected_tunnel1
             }
        ]
        time.sleep(100)

        self.step.genStep(" ############## Send Traffic from TGA2 to Internet ###########")
        # self.sendallTraffic(src=self.traffic_src1, src_ip=self.flow_src_ip1, ping=False,
        #                         src_type='tg', dst_type='internet', wget=True, url=self.url1)

        self.sendallTraffic(src=self.traffic_src1, src_ip=self.flow_src_ip1, ping=False,
                            src_type='tg',
                            dst_type='internet', https=True, http_int='eth1', url=self.url1,
                            curl_count=5)
        time.sleep(5)

        self.step.genStep("######### Verify if the Traffic has Expected Flow Details ########")
        output1 = self.verifyFlowDetail(src_ip=self.flow_src_ip1, dst_ip=self.flow_dst_ip1,
                                            dst_domain=self.flow_dst_ip1, port=self.ports[0],
                                            sp=self.sp1, multiple_details=True,
                                            expected_flow_details=expected_flow_details1,
                                            ended_flow=True, end_time='5m')

        assert (output1) is True

        self.step.genStep("########## Change Appliance Location to'Lower Hut, ,Wellington Region,"
                          "CA,5010,NZ'############### ")
        self.netskope_set_appliance_location(sp=self.sps[0],address=self.app_location3[0],
                                             city=self.app_location3[1], state=self.app_location3[
                2], zipcode=self.app_location3[3], country=self.app_location3[4])
        self.netskope_set_appliance_location(sp=self.sps[1], address=self.app_location3[0],
                                             city=self.app_location3[1], state=self.app_location3[
                2], zipcode=self.app_location3[3], country=self.app_location3[4])
        time.sleep(300)

        self.step.genStep( "############ Get the Newly Discovered POP IPs ################")

        disc_ips2 = self.get_discovered_netskope_ips(appliances=self.HA_apps, expected=True)

        self.step.genInfo("The Newly Discovered POP IPs are %s" % disc_ips2)

        self.step.genStep("######### Verify if the Newly Discovered POP IPs is different from "
                          "Initially Discovered POP IPs ########")

        if disc_ips2 == disc_ips1:
            assert(False, "Failed: Appliance POP IPs Did not change after appliance Location "
                          "Change")
        else:
            self.step.genInfo("Passed : Appliance POP IPs changed after appliance Location Change")

        self.step.genStep(" ############## Send Traffic from TGA2 to Internet ###########")
        # self.sendallTraffic(src=self.traffic_src1, src_ip=self.flow_src_ip1, ping=False,
        #                     src_type='tg', dst_type='internet', wget=True, url=self.url3)
        self.sendallTraffic(src=self.traffic_src1, src_ip=self.flow_src_ip1, ping=False,
                            src_type='tg',
                            dst_type='internet', https=True, http_int='eth1', url=self.url3,
                            curl_count=50)
        time.sleep(5)

        self.step.genStep("######### Verify if the Traffic has Expected Flow Details ########")
        output1 = self.verifyFlowDetail(src_ip=self.flow_src_ip1, dst_ip=self.flow_dst_ip3,
                                        dst_domain=self.flow_dst_ip3, port=self.ports[0],
                                        sp=self.sp1, multiple_details=True,
                                        expected_flow_details=expected_flow_details1,
                                        ended_flow=True, end_time='5m')

        assert(output1,"Traffic Not as Expected after Appliance Location Change")
        self.step.genInfo("Traffic as Expected after Appliance Location Change")







