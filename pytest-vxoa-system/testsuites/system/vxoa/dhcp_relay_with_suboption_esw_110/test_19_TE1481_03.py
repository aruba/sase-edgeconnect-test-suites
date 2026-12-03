import lab_credentials
import pytest
import time

from api.common.apmgm_dependency import *
from api.common.temp_dependency import *
from testsuites.system.common.system_helpers import DhcpHelpers
from templates.vxoa.system_vxoa_dhcp_relay_per_vrf_temp import SystemVxoaDhcpRelayPerVrfTemp

pytestmark = [
    pytest.mark.dhcp_relay_with_suboptions,
    pytest.mark.test_19_TE1481_03
]

class test_19_TE1481_03(SystemVxoaDhcpRelayPerVrfTemp, DhcpHelpers, TestCase):
    """
    author: vasundhara

    Category/group:DHCP_Relay_

    CFD: Bug-id : VXOA-78649

    TE 1481: Automation for VXOA-80576 Mgmtd crash while modifying deployment page ECOS <redacted-ip>_99663
    Test deleting WAN  multiple interfaces (bwan0, bwan1) on Appliance ECVA. & Test deleting LAN  multiple interfaces (blan0, blan1) on Appliance ECVA.
    DHCP relay configured.
    Steps to Reproduce:

    1.Configure DHCP Relay with  lan0 interface.
    2.Add LAN interfaces blan0 with  vlan subinterfaces  and blan1.
    3.Delete LAN interfaces blan0 and blan1.
    4.Validate deployment page is not crashing , giving any error and mgmtd process is up and running.
    5.Validate deleted LAN interfaces are absent.
    """
    def setUp(self):
        self.step = StepGenerator(self.__class__.__doc__)
        self.drive_data = LoadDriveData.getDriveData(os.path.dirname(__file__)+"/drivedata.csv")
        self.sps = [ApMgmGlobals.getAppliance(), ApMgmGlobals.getOtherAppliance()]
        self.spsessions = [ApplianceSession(x) for x in self.sps]
        self.interface_used = self.drive_data['interface'][1]
        self.policy_list = self.drive_data['policy_list']
        self.tb_para = ApMgmGlobals.getTestbed().testbed['parameters']
        self.blan0_subiface_ip = self.drive_data["ip"][0]
        self.blan1_subiface_ip = self.drive_data["ip"][1]
        self.bwan0_subiface_ip = self.drive_data["ip"][2]
        self.bwan1_subiface_ip = self.drive_data["ip"][3]


    def test_19_TE1481_lan03(self):
        self.step.genStep("Configure DHCP Relay with  lan0 interface.")
        json_data = applianceGetBySp(RestURL.DEPLOYMENT, self.sps[0])
        self.interface_data = {self.interface_used: self.tb_para['WINDOWS-ETH1']}
        self.setupDHCPRelayWithSubOptions(json_data=json_data, interface=self.interface_data, appliance=self.sps[0],
                                          per_segment=True, option82=True, suboption1=True, suboption5=True,
                                          suboption10=True, suboption11=True, suboption151=True, suboption152=True,
                                          policy=self.policy_list[0])
        time.sleep(30)
        self.step.genStep("Add LAN interfaces blan0 with  vlan subinterfaces  and blan1.")
        self.add_interface("blan0", self.blan0_subiface_ip, "rtr99", spa=self.sps[0])
        self.add_sub_interface(self.sps[0], "blan0", (lab_credentials.get('ip_1682')), vlan="10")
        self.add_sub_interface(self.sps[0], "blan0", (lab_credentials.get('ip_1686')), vlan="20")
        self.add_interface("blan1",self.blan1_subiface_ip , "rtr98", spa=self.sps[0])
        self.step.genStep("Delete LAN interfaces blan0 and blan1.")
        try:
                x = applianceGetBySp(RestURL.DEPLOYMENT, self.sps[0])
                interfaces_to_delete = ["blan1", "blan0"]
                delete_indexes = [i for i, iface in enumerate(x["modeIfs"]) if iface["ifName"] in interfaces_to_delete]
                for idx in sorted(delete_indexes, reverse=True):
                    x["modeIfs"].pop(idx)
                output = appliancePostBySp(RestURL.DEPLOYMENT, x, self.sps[0])
                error_msg = None
                status_code = getattr(output, "status_code", None)
                logging.info(f"Response status code: {status_code}")
                logging.info(f"Output: {output}")
        except Exception as e:
                error_msg = str(e)
                status_code = getattr(e, "status_code", None)
                logging.error(f"Exception occurred. Status code: {status_code}, Error: {error_msg}")
                assert False, f"Test failed due to error: {error_msg}"

        # Validation: fetch again and assert deleted interfaces are absent
        self.step.genStep("Validate deleted LAN interfaces are absent.")
        time.sleep(180) #time to come up appliance
        x_after = applianceGetBySp(RestURL.DEPLOYMENT, self.sps[0])
        remaining_ifnames = [iface["ifName"] for iface in x_after["modeIfs"]]
        for ifname in interfaces_to_delete:
                assert ifname not in remaining_ifnames, f"Interface {ifname} is still present after deletion!"
        logging.info("Deleted interfaces are not present in modeIfs.")

    def test_19_TE1481_wan03(self):

        # Add WAN interfaces
        self.step.genStep("Add WAN interfaces bwan0 and bwan1.")
        self.add_interface("bwan0", self.bwan0_subiface_ip, "rtr97",lan_wan_side="wan", spa=self.sps[0])
        self.add_interface("bwan1", self.bwan1_subiface_ip, "rtr96",lan_wan_side="wan", spa=self.sps[0])

        # Delete WAN interfaces for verification
        self.step.genStep("Delete WAN interfaces bwan0 and bwan1.")
        try:
            x = applianceGetBySp(RestURL.DEPLOYMENT, self.sps[0])
            interfaces_to_delete = ["bwan1", "bwan0"]
            delete_indexes = [i for i, iface in enumerate(x["modeIfs"]) if iface["ifName"] in interfaces_to_delete]
            for idx in sorted(delete_indexes, reverse=True):
                x["modeIfs"].pop(idx)
            output = appliancePostBySp(RestURL.DEPLOYMENT, x, self.sps[0])
            error_msg = None
            status_code = getattr(output, "status_code", None)
            logging.info(f"Response status code: {status_code}")
            logging.info(f"Output: {output}")
        except Exception as e:
            error_msg = str(e)
            status_code = getattr(e, "status_code", None)
            logging.error(f"Exception occurred. Status code: {status_code}, Error: {error_msg}")
            assert False, f"Test failed due to error: {error_msg}"

        # Validation: fetch again and assert deleted interfaces are absent
        self.step.genStep("Validate deleted WAN interfaces are absent.")
        time.sleep(180)
        x_after = applianceGetBySp(RestURL.DEPLOYMENT, self.sps[0])
        remaining_ifnames = [iface["ifName"] for iface in x_after["modeIfs"]]
        for ifname in interfaces_to_delete:
            assert ifname not in remaining_ifnames, f"Interface {ifname} is still present after deletion!"
        logging.info("Deleted interfaces are not present in modeIfs.")


    def tearDown(self):
        self.del_interface(self.sps[0], "blan0")
        self.del_interface(self.sps[0], "blan1")
        self.del_interface(self.sps[0], "bwan1")
        self.del_interface(self.sps[0], "bwan0")
