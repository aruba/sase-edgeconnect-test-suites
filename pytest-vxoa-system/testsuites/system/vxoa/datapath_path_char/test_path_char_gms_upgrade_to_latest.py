import pytest
from api.common.gms_dependency import *
from api.common.temp_dependency import *

pytestmark = [
    pytest.mark.systemtest_vxoa_path_char,
    pytest.mark.datapath_path_char_common,
    pytest.mark.test_path_char_gms_upgrade_to_latest,
    pytest.mark.skip()
]
class TestPathCharGmsUpgradeToLatest(SystemGmsUpgradeOnlyCliTemp,SystemVxoaPathCharTemp):
    """
    VXOA-45946: Upgrade orchetsrator, verify pathchar stats no changes in new version
    author: zdai
    """
    def init(self):
        self.bonding_policy = 1
        self.overlay_name = "gms2latest"
        self.delay_jitter_loss = "0 50 0"
        self.ratio_low = 4
        self.ratio_high = 20
        self.multiCrossConnect = {"Group1": [self.wan_labels[self.drive_data['wan_labels'][0]],
                                             self.wan_labels[self.drive_data['wan_labels'][1]]]}
        self.overlayType = "Cross"

    def systemVxoaPathCharTemp(self):
        # The latest version
        self.test_version = '8.1.5'

        host = dict(GmsTestGlobals.getGMSHost())
        host['login'] = 'root'
        host['password'] = '<set-gms-root-password>'
        # GMS root session, used to install software
        self.gms_install_sess = session.Gms_Shell(host)
        # Another GMS root session, used to configure file /home/gms/currentVersion.txt and get version
        self.gms_verify_sess = session.Gms_Shell(host)
        self.orig_version = self.__getCurrentVersion()
        self.fname = "SystemGmsUpgradeOnlyCliTemp.out"
        self.step.genInfo("GMS version is: %s" % self.orig_version)

        # Upgrade from current version to self.test_version directly
        # A little trick - input text "5.2.5.18603" to /home/gms/currentVersion.txt
        # Installation script will skip the phrase - switch to 5.2.5.18603, so it can upgrade to test_version directly
        self.step.genStep("Upgrade GMS to version %s" % self.test_version)
        self.gms_verify_sess.execute("echo '5.2.5.18603' > /home/gms/currentVersion.txt")
        assert_true(self.__installViaScript(self.test_version))

        self.step.genStep("Wait for another 30 seconds to make sure gms server is still up.")
        assert_true(self.__getStatus(self.test_version))
        self.step.genStep("Config appliances, overlay and wanem then verify path-char.")
        self.configLabelsOnSP()
        self.configACLPolicy()
        self.configOverlay()
        self.configureDelayJitterLossOnWanem()
        self.step.genStep('1.Verify pathchar on appliance TX state is Send,RX state is receive')
        self.sendIperfTraffic()
        time.sleep(10)
        self.verifyPathchar(self.spsessions[0], txstate="Send", rxstate="Receive")
        self.step.genStep('2.Verify pathchar after 1min, TX state is Short Idle,RX state is Idle')
        time.sleep(65)
        self.verifyPathchar(self.spsessions[0], txstate='Short Idle', rxstate="Idle")
        self.step.genStep('3.Verify pathchar send traffic again, TX state is Send,RX state is Receive')
        self.sendIperfTraffic()
        time.sleep(10)
        self.verifyPathchar(self.spsessions[0], txstate="Send", rxstate="Receive")
        self.step.genStep('4.Verify pathchar after 6min TX state is Long Idle,RX state is Idle')
        time.sleep(370)
        self.verifyPathchar(self.spsessions[0], txstate='Long Idle', rxstate="Idle")
        self.step.genStep('5.Verify pathchar send traffic again, TX state is Send,RX state is Receive')
        self.sendIperfTraffic()
        time.sleep(10)
        self.verifyPathchar(self.spsessions[0], txstate="Send", rxstate="Receive")

    def test_path_char_gms_upgrade_to_latest(self):
        self.systemVxoaPathCharTemp()

    def tearDown(self):
        try:
            self.step.genStep('Restore all settings.')
            rmWanemDelay(self.wanemsessions[0])
            rmWanemDelay(self.wanemsessions[1])
            closeWanemCliSession(self.wanemsessions[0])
            closeWanemCliSession(self.wanemsessions[1])
            self.__abortSendTrafficsByIperf()
            self.gmsrest.removeApplyOverlay()
            self.gmsrest.delOverlays()
            clearAllTgInfos(self.tgs_info)
            list(map(lambda x: x.close(), self.spsessions))

            self.step.genStep("Restore to original version.")
            assert_true(self.__installViaScript(self.orig_version))
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)
        finally:
            self.gms_verify_sess.execute("rm -f %s" % self.fname)
            self.gms_install_sess.close()
            self.gms_verify_sess.close()

    def __getGmsCurrentVersion(self):
        """
        Get current appliance version.
        """
        response = self.gms_verify_sess.execute("/home/gms/gms/gmsadmin status")
        version = re.findall(r'Release\s*([\.0-9]*)', response)[0]
        return version

    def __installViaScript(self, version):
        """
        Install GMS software using script /root/dailyupdate.sh.
        """
        """
        self.gms_install_sess.execute(
            "/root/dailyupdate.sh -v %s -a testAccount -k HSZDukdhidSkc11ekn2rprKUikrowKBh -b 5.2.5.18603 > %s &" % (
            version, self.fname))
        """
        os.environ['GMS_BRANCH'] = version
        os.system("python /root/upgrade_gms.py")
        self.step.genInfo("Verify the installed GMS software is the expected one and it's running.")
        return self.__getStatus(version)

    def __getStatus(self, version):
        for i in range(10):
            self.step.genInfo("==============Try %s===============" % int(i + 1))
            self.step.genInfo("Wait for 30 seconds.")
            time.sleep(30)
            response = self.gms_verify_sess.execute("/home/gms/gms/gmsadmin status")
            self.step.genInfo(response)
            act_version = self.__getCurrentVersion()
            if version in act_version:
                if "6.2" in version or "7.1" in version:
                    if "Standalone Server uptime" in response:
                        return True
                else:
                    if "GMS Server is up and servicing requests." in response:
                        return True
        self.step.genInfo(self.gms_verify_sess.execute("cat %s" % self.fname))
        return False
