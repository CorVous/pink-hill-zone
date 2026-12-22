cd WORKDIR; export NORAY=1
python ana.py | tail -1; python contact.py | tail -c 30; python mkst.py | grep loose
