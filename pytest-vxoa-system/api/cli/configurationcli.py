from session import waitForAppliancesToReboot
import re
class ConfigurationCli(object):
    """
    Define appliance configuration methods
    """

    def getActiveConfigurationFile(self, spsession):
        """
        Get current active configuration file.
        """

        output = spsession.execute("show configuration files")

        lines = output.split("\r\n")
        lines_count = len(lines)
        for line in lines:
            if "(active)" in line:
                active_file = line.split()[0]
                break
            else:
                active_file = ""

        return active_file

    def restoreConfigurationFile(self, spsession, cfgfile):
        cmd = "configuration reboot-next %s" % cfgfile
        spsession.execute(cmd)
        spsession.execute('y')
        waitForAppliancesToReboot([spsession])
    def backupRunningCfg(self, spsession, srccfg, bak):
        cmd = "configuration copy %s %s" % (srccfg, bak)
        spsession.execute(cmd)

    def getDefaultRouter(self, spsession):
        cfg = spsession.execute("show running-conf")
        def_router = re.findall("\s+system router (rtr\d+).*wan0", cfg, re.M)[0]
        return def_router
