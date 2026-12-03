import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *

pytestmark = [
    pytest.mark.systemtest_netskope_orch,
    pytest.mark.systemtest_netskope_orch_mini,
    pytest.mark.test_vxoa_tc02_netskope_orch_verify_association
]
class test_vxoa_tc02_netskope_orch_verify_association(SystemNetskopeOrchTemp, TestCase):
    """
    Verify Netskope Association & corresponding Audit Log
    author: Nithya Veluswamy

    STEPS:
    1. Configure WAN/LAN Labels to WAN/LAN Ports on ECVA
    2. Configure WAN/LAN Labels to WAN/LAN Ports on ECVB
    3. Configure WAN/LAN Labels to WAN/LAN Ports on ECVC
    4. Configure Netskope Primary & Secondary Labels.
    5. Create Overlay & Add Netskope Cloud in Overlay Breakout
    6. Apply the Overlay Created on ECVA,ECVB & ECVC
    7. Associate Netskope to All Appliances.
    8. Verify if Netskope Association Audit Log is Present
    9. Create a Loopback interfaces thru' Orchestrartion
    10.
    """

    def test_vxoa_tc02_netskope_orch_verify_association(self):
        self.create_label(type="lan", name=self.loopback_orch_label, active=True)
        self.create_label(type="lan", name='Voice', active=True)
        self.create_label(type="lan", name='Data', active=True)
        self.create_label(type="wan", name='MPLS1', active=True)
        self.create_label(type="wan", name='INET1', active=True)
        self.create_label(type="wan", name='LTE', active=True)
        self.create_label(type="wan", name='INET2', active=True)
        self.create_label(type="wan", name='INET3', active=True)
        self.create_label(type="wan", name='INET4', active=True)

        self.step.genStep("########## Configure WAN/LAN Labels to WAN/LAN Ports on ECVA #########")
        self._add_Lan_WAN_label(interface="wan0", sp=self.sps[0], lable="MPLS1", type="wan")
        self._add_Lan_WAN_label(interface="wan1", sp=self.sps[0], lable="LTE", type="wan")
        self._add_Lan_WAN_label(interface="wan2", sp=self.sps[0], lable="INET1", type="wan")
        self._add_Lan_WAN_label(interface="wan3", sp=self.sps[0], lable="INET2", type="wan")
        self._add_Lan_WAN_label(interface="lan0", sp=self.sps[0], lable="Voice", type="lan")
        self._add_Lan_WAN_label(interface="lan2", sp=self.sps[0], lable="Data", type="lan")

        self.step.genStep("########## Configure WAN/LAN Labels to WAN/LAN Ports on ECVB #########")
        self._add_Lan_WAN_label(interface="wan0", sp=self.sps[1], lable="MPLS1", type="wan")
        self._add_Lan_WAN_label(interface="wan2", sp=self.sps[1], lable="INET1", type="wan")
        self._add_Lan_WAN_label(interface="wan3", sp=self.sps[1], lable="INET2", type="wan")
        self._add_Lan_WAN_label(interface="lan0", sp=self.sps[1], lable="Voice", type="lan")

        self.step.genStep("########## Configure WAN/LAN Labels to WAN/LAN Ports on ECVC ########")
        self._add_Lan_WAN_label(interface="wan0", sp=self.sps[2], lable="MPLS1", type="wan")
        self._add_Lan_WAN_label(interface="wan1", sp=self.sps[2], lable="LTE", type="wan")
        self._add_Lan_WAN_label(interface="lan0", sp=self.sps[2], lable="Voice", type="lan")

        self.step.genStep("###### Configure Netskope Primary & Secondary Labels ########")
        self.configure_netskope(primary_labels=self.netskope_primary_labels,
                                backup_labels=self.netskope_backup_labels,secondary_labels=
                                self.netskope_secondary_labels)

        self.step.genStep("####### Create Overlay & Add Netskope Cloud in Overlay Breakout #######")
        self.create_netskope_bio()
        #time.sleep(20)
        self.step.genStep("####### Apply the Overlay Created on ECVA,ECVB & ECVC ############")
        self.apply_netskope_bio()

        self.step.genStep("########### Associate Netskope to All Appliances #############")
        self.associate_appliance_to_netskope()
        time.sleep(500)

        self.step.genStep("######## Capture Audit Log for last 10 Mins #############")
        AuditLog = self.get_audit_log(duration=12)
        self.step.genStep("######### Verify if Netskope Association Audit Log is Present "
                          "###########")
        self.verify_netskope_association_auditlog(AuditLog)

        self.step.genStep("########### Create a Loopback interfaces thru' Orchestrartion ########")
        self.create_loopback_orch()