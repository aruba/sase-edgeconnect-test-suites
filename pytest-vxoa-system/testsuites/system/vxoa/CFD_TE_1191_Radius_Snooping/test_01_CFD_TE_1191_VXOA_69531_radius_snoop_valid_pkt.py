import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *
import os

pytestmark = [
    pytest.mark.test_CFD_TE_1191_VXOA_69531_radius_snooping,
    pytest.mark.test_01_CFD_TE_1191_VXOA_69531_radius_snoop_valid_pkt
]
class test01CFDTE1191VXOA69531RadiusSnoopValidPkt(systemVxoaRadiusSnoopingCFDTemp, unittest.TestCase):
    """
    TE-1191:    Tunneld hangs and crashes while snooping RADIUS packets with improper attribute length values
                VXOA-69531 Appliance rebooted due to process tunneld in non-responsive <redacted-ip>_94654
                Setup file for testcases automation scripts.
    author:     pavan
    Topology:
                TGA[client] ------------------------ ECVA------------wanem-------------ECVB------------------------TGB[Server]
                Run Radius                                                                                          Run radius
                client utility                                                                                     sever utility
                eth1 IP:<redacted-ip>             Lan0 IP:<redacted-ip>                 Lan0 IP:<redacted-ip>         eth1 IP:<redacted-ip>

    Test steps:
                1. The above topology will be used
                2. The custom client scripts will be used on TG-A to emulate Radius client
                3. The custom server script  will be used on TG-B to emulate Radius server
                4. The IP addressing indicated on the lan side of DUTs and TGs has to be used exactly as  shown in the image,
                   this is because the custom script uses the same .
                5. There are 3 client side utilities (compiled c scripts) which are for generating pkts with malformed attribute,
                   attribute length =0, and incorrect attribute length respectively.
                   There is another client side utility for valid pkts which will be used for verification.
                   These need to be used on TG-A
                6. There is a Server side utility that will emulate the Radius CPPM server when launched
                7. Custom Template file needs to copied to appliance (DUT) for radius snooping to happen

    Supported VXOA version: 9.2.0+
    Feature:                Radius Snooping
    Keyword:                Radius Snooping
    Category/Group:         test_CFD_TE_1191_VXOA_69531_radius_snooping
    """

    def init(self):
        self.step = StepGenerator(self.__class__.__doc__)
        self.tb_params = ApMgmGlobals.getTestbed().testbed['parameters']
        self.drive_data = LoadDriveData.getDriveData(
            os.path.dirname(sys.modules[self.__class__.__module__].__file__) + "/drivedata.csv")
        self.step.genInfo("Hi inside testcase")
        self.filenames = self.drive_data['files']
        self.destination_path = self.drive_data['dest_path']
        self.tgs_instrumented_ip = self.drive_data['tgs_instrumented_ip']
        self.tgs_nw_ip = self.drive_data['tgs_nw_ip']
        self.appliances_instrumented_ip = self.drive_data['appliances_instrumented_ip']
        self.log_patterns = self.drive_data['log_patterns']
        self.sps = ApMgmGlobals.getallAppliance()
        self.spsessions = [ApplianceSession(x) for x in self.sps]
        self.tgs = createSpecificTgInfos(self.drive_data['tgs_name'], 'full')
        self.gmsrest = GmsRest()

        self.dep_interfaces = self.drive_data['dep_interfaces']
        self.dep_labels = self.drive_data['dep_labels']
        self.dep_fwmodes = self.drive_data['dep_fwmodes']
        self.dep_zones = self.drive_data['dep_zones']
        self.all_segments = self.drive_data['all_segments']
        self.all_lan_labels = self.drive_data['all_lan_labels']
        self.all_wan_labels = self.drive_data['all_wan_labels']

        # Overlay
        self.ol = self.drive_data['overlay_name'][0]
        self.overlay_enable = True
        self.overlay_bonding_policy = 3
        self.overlay_cross_connect = False
        self.overlay_traffic_class = 1
        self.overlay_boost_traffic = False

        self.gmsrest = GmsRest()
        self.lan_labels = self.gmsrest.getLANLabels()
        self.wan_labels = self.gmsrest.getWANLabels()
        self.acl_name = self.drive_data['acl_name'][0]
        self.acl_config = [self.drive_data['acl_config']]


    def test_01_CFD_TE_1191_VXOA_69531_radius_snoop_valid_pkt(self):

        self.step.genInfo(" start radius server utility %s on server - tgb " %self.filenames[0])
        self.start_radius_server_utility(self.tgs[1])

        self.step.genInfo(" start radius client utility %s on client - tga " %self.filenames[3])
        self.start_radius_client_utility(self.tgs[0], self.filenames[3])

        self.tun_output = self.tunbug_cmd_verify()
        assert_equal(self.tun_output["User IP"], self.tgs_instrumented_ip[0], "Radius Snooping is FAILED")

        self.verify_var_log_files(self.spsessions[0])

    def tearDown(self):
        try:
            self.step.genStep("Stop radius server utilities")
            self.stop_radius_server_utility(self.tgs[1])
            # self.stop_radius_client_utility(self.tgs[0])
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)
