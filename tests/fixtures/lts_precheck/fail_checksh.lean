import OMAStatements.S_demo_item

-- FAIL_LTS_CHECK
theorem OMA.solution : type_of% @OMA.S_demo_item.main := by
  trivial
