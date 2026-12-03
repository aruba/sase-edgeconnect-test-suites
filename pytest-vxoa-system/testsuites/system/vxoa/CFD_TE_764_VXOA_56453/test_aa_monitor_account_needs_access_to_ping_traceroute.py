import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *
from templates.vxoa.system_vxoa_56453_cfd_temp import SystemVxoa56453CFDTemp

pytestmark = [
    pytest.mark.test_traceroute,
    pytest.mark.test_aa_monitor_account_needs_access_to_ping_traceroute
]
class TestMonitorAccountPingTraceroute(SystemVxoa56453CFDTemp, TestCase):
    """
    VXOA-61638: Test for checking ping, traceroute from monitor account TE-764: VXOA-56453
    Features: CFD, ping, traceroute, VRF, monitor
    author: Anil Rao
    """

    def test_aa_monitor_account_needs_access_to_ping_traceroute(self):
        self.add_segments()
        self.set_label()
        self.enableSubnetSharing_vrf(self.sps)
        self.update_deployment_profile_vrf(self.sp1) # This is called to set labels, vrfs, fwmodes and zones on interfaces
        self.update_deployment_profile_vrf(self.sp2) # This is called to set labels, vrfs, fwmodes and zones on interfaces
        self.removeBIO()
        self.monitor = "monitor"
        self.gid = 1001
        self.ecva_hostname = applianceGetBySp(RestURL.HOSTNAME, self.sp1)['hostname']
        self.flag = 1
        self.traceroute_flag= 0
        self.ping_flag = 0

        self.step.genStep("Get the users data from appliance REST")
        users_data = applianceGetBySp(RestURL.USERS, self.sp1)
        self.step.genStep("Check if users data has monitor user")
        if self.monitor in list(users_data['users'].keys()):
            self.step.genStep("users data has {} user, check if it is enabled".format(self.monitor))
            if users_data['users'][self.monitor]['enable'] != True:
                self.step.genStep("{} user is not enabled, enable it".format(self.monitor))
                users_data['users'][self.monitor]['enable'] = True
                self.step.genStep("{} user is enabled, posting the REST data".format(self.monitor))
                appliancePostBySp(RestURL.USERS, users_data, self.sp1)
        else:
            self.step.genStep("users data has no {} user, adding it".format(self.monitor))
            user_monitor = {self.monitor: {
                "self": self.monitor,
                "enable": True,
                "gid": self.gid,
                "password": "",
                "pwtype": 2
                }
            }
            users_data['users'].update(user_monitor)
            self.step.genStep("posting the REST data".format(self.monitor))
            appliancePostBySp(RestURL.USERS, users_data, self.sp1)

        self.step.genStep("Login to tga, from there login to ECVA using {} username".format(self.monitor))
        self.src_sess1.sendline("rm -rf /root/.ssh/known_hosts")
        self.src_sess1.sendline("sshpass -p {0} ssh -o StrictHostKeyChecking=no {0}@{1}".format(self.monitor, self.ecva_mgmt_ip))
        self.src_sess1.expect("{} >".format(self.ecva_hostname), timeout=90)
        self.src_sess1.sendline("en")
        self.src_sess1.expect("{} #".format(self.ecva_hostname), timeout=90)
        conf_t_output = self.src_sess1.execute("conf t")
        self.step.genInfo("Conf_t_output: \n {}".format(conf_t_output))
        if "Unrecognized command" not in conf_t_output:
            self.flag = 0
            self.src_sess1.execute("exit")

        self.traceroute_flag = self.traceroute_status(self.src_sess1, self.flow_dst_ip)
        self.ping_flag = self.ping_status(self.src_sess1, self.flow_dst_ip)

        self.src_sess1.execute("exit")

        assert self.flag and self.traceroute_flag and self.ping_flag, 'monitor account not able to ping/traceroute successfully! user_status:{}, traceroute_status:{}, ping_status:{}'.format(
            self.flag, self.traceroute_flag, self.ping_flag)

    def tearDown(self):
        try:
            self.step.genInfo("Restore settings as part of Tear down process.")
            for src_sess in self.all_src_sess:
                src_sess.close()
            list(map(lambda x: x.execute("write memory"), self.allspsessions))
            list(map(lambda x: x.close(), self.allspsessions))
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)