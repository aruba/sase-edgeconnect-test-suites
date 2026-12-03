URL=(signin.webex.com zoho.com)
j=0
while [ "$j" -le 50 ]
do
        for i in ${URL[@]}
        do
                curl -I -k https://"$i"
        done
        j=$(expr "$j" + 1)
done
