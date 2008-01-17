RCC4=pyrcc4
RES_FILE=Resources.qrc

Resources.py: $(RES_FILE)
	$(RCC4) -o $@ $<
