class SystemCli(object):
    """
    Used to get and set system parameters.
    """

    def checkIPIDandSynEnabled(self, spsession):
        output = spsession.execute("show system")
        lines = output.split("\r\n")
        syn_enabled = False
        ipid_enabled = False
        for line in lines:
            if "Auto SYN Enabled:\t\tyes" in line:
                syn_enabled = True
                continue
            if "Auto IP ID Enabled:\t\tyes" in line:
                ipid_enabled = True
                continue

            if syn_enabled == True and ipid_enabled == True:
                return True

        return False

    def setIPIDandSyn(self, spsession, ipid="enable", syn="enable"):
        cmd = "system auto-ipid " + ipid
        spsession.execute(cmd)
        cmd = "system auto-syn " + syn
        spsession.execute(cmd)

    def getAutoIpid(self, spsession):
        output = spsession.execute("show system")
        lines = output.split("\r\n")

        auto_ipid = "disable"
        for line in lines:
            if "Auto IP ID Enabled:" in line:
                if line.split(":")[1] == "\t\tyes":
                    auto_ipid = "enable"
                elif line.split(":")[1] == "\t\tno":
                    auto_ipid = "disable"
                break
            else:
                continue

        return auto_ipid

    def getAutoSyn(self, spsession):
        output = spsession.execute("show system")
        lines = output.split("\r\n")

        auto_syn = "disable"
        for line in lines:
            if "Auto SYN Enabled:" in line:
                if line.split(":")[1] == "\t\tyes":
                    auto_syn = "enable"
                elif line.split(":")[1] == "\t\tno":
                    auto_syn = "disable"
                break
            else:
                continue

        return auto_syn


