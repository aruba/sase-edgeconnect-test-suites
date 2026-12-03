import pytest
import time

from api.common.apmgm_dependency import *
from api.common.temp_dependency import *
from templates.vxoa.system_vxoa_app_express_te_1354_temp import AppExpressTe1354Temp


pytestmark = [
    pytest.mark.test_CFD_TE_1354_VXOA_75749_ping_qoe,
    pytest.mark.test_aa_CFD_TE_1354_ping_qoe_setup
]
class TestAaCfdTe1354PingQoeSetup(AppExpressTe1354Temp, TestCase):
    """
    VXOA-78835: TE-1354 CFD setup testcase
    author: mchavda
    Category/group: Application classification
    Feature:AppExpress ping_qoe
    CFD: VXOA-75749 and TE-1354
    Supported version: 9.4.3.x+
    Steps:
    Step-1: Start dhcpd services on Wanem
    Step-2: Start vadvd services on Wanem
    Step-3: Allow MASQUERADE to reach internet through wanem
    Step-4: Update deployment profile to default for ECVA, ECVB and ECVC
    Step-5: Configure ECVA as Hub site
    Step-6: Create default loopback orchestration
    Step-7: Configure DNS Proxy
    Step-8: Enable and disabled, new stats collector and lagecy stats collector respectively
    Step-9: Add DNS nameserver <redacted-ip> in resolve.conf in TGB1 and TGC1
    Step-10: Clean up all config in the teardown
    """
    def init(self):
        self.wanem_sess = createWanemCliSession(0)
        self.wanem_name = self.wanem_sess.session['name']

    def test_aa_CFD_TE_1354_ping_qoe_setup(self):

        self.step.genStep("First perform cleanup to avoid zscaler cloud side errors like entry already exists")
        self.associate_appliance_to_zscaler(remove_all=True)
        self.step.genInfo("Sleeping for Tunnels/Location to get Removed")
        self.configure_geo_location_appliance(self.ecvb_nepk)
        self.step.genStep("Start dhcpd, dhcpd6 and radvd services on %s" % self.wanem_name)
        dhcpd_status = self.wanem_sess.execute("systemctl status dhcpd")
        self.step.genInfo(dhcpd_status)
        if "active (running)" not in dhcpd_status:
            self.wanem_sess.execute("systemctl start dhcpd")
            time.sleep(10)
            dhcpd_status = self.wanem_sess.execute("systemctl status dhcpd")
            self.step.genInfo(dhcpd_status)
        assert_true("active (running)" in dhcpd_status)
        radvd_status = self.wanem_sess.execute("systemctl status radvd")
        self.step.genInfo(radvd_status)
        if "active (running)" not in radvd_status:
            self.wanem_sess.execute("systemctl start radvd")
            time.sleep(10)
            radvd_status = self.wanem_sess.execute("systemctl status radvd")
            self.step.genInfo(radvd_status)
        assert_true("active (running)" in radvd_status)
        masquerade_status = self.wanem_sess.execute("iptables -t nat -L")
        self.step.genInfo(masquerade_status)
        if "MASQUERADE" not in masquerade_status:
            self.wanem_sess.execute("iptables -t nat -A POSTROUTING -o eth0 -j MASQUERADE")
        masquerade_status1 = self.wanem_sess.execute("iptables -t nat -L")
        self.step.genInfo(masquerade_status)
        assert_true("MASQUERADE" in masquerade_status1)
        # labels = ['MPLS1', 'INET1', 'INET2', 'NoLabel', 'NoLabel', 'NoLabel']
        labels = ['NoLabel', 'NoLabel', 'NoLabel', 'NoLabel', 'NoLabel', 'NoLabel']
        self.update_deployment_profile(sp=self.spa, all_update=False, label_update=True, fwmode_update=True,
                                       labels=labels)
        self.update_deployment_profile(sp=self.spb, all_update=False, label_update=True, fwmode_update=True,
                                       labels=labels)
        self.update_deployment_profile(sp=self.spc, all_update=False, label_update=True, fwmode_update=True,
                                       labels=labels)

        self.configure_hub_site(sps=[self.spa], role=1)
        self.apply_loopback_orchestration()
        self.config_dns_proxy(sps=self.spb, loopback=self.loopback_int, serverA_caching='on', serverB_caching='on',
                              serverA_addr=self.dnsserversA, serverB_addr=self.dnsserversB,
                              serverA_domains=self.wildcard_domains)

        isEnabled = self.get_stats_collection_migration_status()
        if isEnabled['advanceStatsCollectionEnabled'] == False:
            # if it already enabled, it's returning 500 error, with message "New stats collection is already enabled."
            # 500 error code is handled by urllib library code so basically it's call failure. that a reason we are calling if it's only false.
            out1 = self.enable_advance_stats_collection()
            assert_true(out1['advanceStatsCollectionEnabled'])
            self.step.genInfo(out1)
        else:
            assert_true(isEnabled['advanceStatsCollectionEnabled'])
        if isEnabled['legacyStatsCollectionDisabled'] == False:
            out2 = self.disable_legacy_stats_collection()
            assert_true(out2['legacyStatsCollectionDisabled'])
            self.step.genInfo(out2)
        else:
            assert_true(isEnabled['legacyStatsCollectionDisabled'])

        self.add_nameserver_tg(tg=self.traffic_src2, nameserver=self.dnsserversA)
        self.add_nameserver_tg(tg=self.traffic_dst1, nameserver=self.dnsserversA)

    def tearDown(self):
        try:
            self.step.genInfo("Restore settings as part of Tear down process.")
            self.resetFlows()
            for src_sess in self.all_src_sess:
                src_sess.close()
            for dst_sess in self.all_dst_sess:
                dst_sess.close()
            list(map(lambda x: x.execute("write memory"), self.allspsessions))
            list(map(lambda x: x.close(), self.allspsessions))
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)
