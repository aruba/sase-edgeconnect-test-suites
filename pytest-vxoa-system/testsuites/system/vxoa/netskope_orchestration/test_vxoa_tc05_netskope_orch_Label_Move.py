import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *


pytestmark = [
    pytest.mark.systemtest_netskope_orch,
    pytest.mark.test_vxoa_tc05_netskope_orch_Label_Move
]
class test_vxoa_tc05_netskope_orch_Label_Move(SystemNetskopeOrchTemp, TestCase):
    """
    Verify Netskope Tunnels & Traffic after a Interface Label Move.
    author: Nithya Veluswamy
    Category/group: Cloud Services
    Feature: Netskope Orchestration
    Supported version: 9.3.x.x +

    STEPS:

    1. Get the The Discovered POP IPs
    2. Move INET1 to Primary, INET2 to Secondary & LTE to Backup.
    3. Capture Audit Log for last 10 Mins
    4. Verify if Netskope Label Move Audit Log is Present
    5. Verify the state of Primary Third Party Tunnels Formed
    6. Verify the state of Secondary Third Party Tunnels Formed
    7. Verify the state of Backup Third Party Tunnels Formed
    """
    def test_vxoa_tc05_netskope_orch_Label_Move(self):

        self.step.genStep("######### Get the The Discovered POP IPs #############")
        self.get_discovered_netskope_ips(appliances=self.HA_apps, expected=True)

        self.step.genStep("######### Move INET1 to Primary, INET2 to Secondary & LTE to Backup  "
                          "#############")
        primary_labels = self.netskope_secondary_labels
        secondary_labels = self.netskope_backup_labels
        backup_labels = self.netskope_primary_labels

        self.configure_netskope(primary_labels=primary_labels,
                                secondary_labels=secondary_labels, backup_labels=backup_labels)

        self.step.genStep("######### Capture Audit Log for last 10 Mins #############")
        AuditLog = self.get_audit_log(duration=10)

        self.step.genStep("######### Verify if Netskope Label Move Audit Log is Present "
                          "###########")
        self.verify_interface_label_move_auditlog(AuditLog)

        self.step.genStep("############ Verify the state of Primary Third Party Tunnels Formed "
                          "########")
        for label in primary_labels:
            tunnel = "ThirdParty_Netskope_" + label + "_Primary_N1"
            flag1 = self.check_passthrough_tunnel_state(sps=[self.sps[0]], tunnel=tunnel, expected_admin_status='up', expected_oper_status='Up - Active')
            tunnel = "ThirdParty_Netskope_" + label + "_Primary_N2"
            flag2 = self.check_passthrough_tunnel_state(sps=[self.sps[0]], tunnel=tunnel, expected_admin_status='up', expected_oper_status='Up - Active')

        self.step.genStep("############ Verify the state of Secondary Third Party Tunnels "
                          "Formed ########")
        for label in secondary_labels:
            tunnel = "ThirdParty_Netskope_" + label + "_Secondary_N1"
            flag1 = self.check_passthrough_tunnel_state(sps=[self.sps[0]], tunnel=tunnel,
                                                        expected_admin_status='up',
                                                        expected_oper_status='Up - Active')
            tunnel = "ThirdParty_Netskope_" + label + "_Secondary_N2"
            flag2 = self.check_passthrough_tunnel_state(sps=[self.sps[0]], tunnel=tunnel,
                                                        expected_admin_status='up',
                                                        expected_oper_status='Up - Active')

        self.step.genStep("############ Verify the state of Backup Third Party Tunnels Formed "
                          "########")
        for label in backup_labels:
            tunnel = "ThirdParty_Netskope_" + label + "_Backup_N1"
            flag1 = self.check_passthrough_tunnel_state(sps=[self.sps[0]], tunnel=tunnel, expected_admin_status='up', expected_oper_status='Up - Active')
            tunnel = "ThirdParty_Netskope_" + label + "_Backup_N2"
            flag2 = self.check_passthrough_tunnel_state(sps=[self.sps[0]], tunnel=tunnel, expected_admin_status='up', expected_oper_status='Up - Active')

    def tearDown_Case(self):
        self.configure_netskope(primary_labels=self.netskope_primary_labels,
                                secondary_labels=self.netskope_secondary_labels,
                                backup_labels=self.netskope_backup_labels)
