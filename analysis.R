# Task switching: analysis
# Reads the PsychoPy data files, calculates the three effects for each
# participant and draws the response times.
#
# How to run it: set the working directory to the folder of this script
# (RStudio: Session > Set Working Directory > To Source File Location).

library(ggplot2)

# ---- 1. Settings -----------------------------------------------------------

use_pilot <- TRUE   # TRUE = read the pilot files, FALSE = read the real data
min_rt    <- 0.2    # faster responses (in seconds) are treated as anticipations

# ---- 2. Load the data ------------------------------------------------------

files <- list.files("data", pattern = "\\.csv$", full.names = TRUE)

# Files recorded in Pilot mode start with "pilot_"
is_pilot <- startsWith(basename(files), "pilot_")
files <- files[is_pilot == use_pilot]

# The columns that we need
needed <- c("digit", "practice", "rule", "transition",
            "congruent", "resp.corr", "resp.rt")

# Read one file and keep only the columns we need
read_one <- function(file) {
  d <- read.csv(file, fileEncoding = "UTF-8-BOM")
  if (!all(needed %in% names(d))) return(NULL)   # skip files without them
  d <- d[!is.na(d$digit), ]             # rows without a digit are not trials
  data.frame(
    file       = basename(file),
    practice   = d$practice,
    rule       = d$rule,
    transition = d$transition,
    congruent  = d$congruent,
    correct    = d$resp.corr,
    rt         = d$resp.rt
  )
}

all_trials <- do.call(rbind, lapply(files, read_one))

# A complete session has 194 test trials: leave out interrupted sessions
test <- all_trials[all_trials$practice == 0, ]
n_test <- table(test$file)
complete <- names(n_test)[n_test == 194]
test <- test[test$file %in% complete, ]

if (nrow(test) == 0) stop("No complete session found in the data folder.")

# One file = one participant
test$participant <- factor(test$file, labels = seq_along(unique(test$file)))

# ---- 3. Clean the data -----------------------------------------------------

# The first trial of a mixed block is neither a switch nor a repeat
test <- test[test$transition != "first", ]
test$transition <- factor(test$transition,
                          levels = c("single", "repeat", "switch"))

# Response times: only correct responses, no anticipations
good <- test[test$correct == 1 & !is.na(test$rt) & test$rt >= min_rt, ]
good$rt_ms <- good$rt * 1000

cat("Complete sessions:", length(complete), "\n")
cat("Test trials:", nrow(test), "- used for response times:", nrow(good), "\n\n")

# ---- 4. Means for each condition -------------------------------------------

rt_means  <- aggregate(rt_ms ~ participant + transition, data = good, FUN = mean)
acc_means <- aggregate(correct ~ participant + transition, data = test, FUN = mean)

means <- merge(rt_means, acc_means)
means <- means[order(means$participant, means$transition), ]
print(means, digits = 3, row.names = FALSE)

# ---- 5. The three effects, one row for each participant --------------------

mixed <- good[good$transition != "single", ]

# Mean response time of the rows that we choose, for each participant
mean_rt <- function(data, rows) {
  tapply(data$rt_ms[rows], data$participant[rows], mean)
}

effects <- data.frame(
  participant = levels(test$participant),
  switch_cost = mean_rt(good, good$transition == "switch") -
                mean_rt(good, good$transition == "repeat"),
  mixing_cost = mean_rt(good, good$transition == "repeat") -
                mean_rt(good, good$transition == "single"),
  congruency  = mean_rt(mixed, mixed$congruent == 0) -
                mean_rt(mixed, mixed$congruent == 1)
)

cat("\nEffects in ms\n")
print(effects, digits = 3, row.names = FALSE)

# ---- 6. Plot ---------------------------------------------------------------

# Every small dot is one trial. The large dot is the mean, the bar is its
# 95% confidence interval, calculated over the trials of one participant.
mean_ci <- function(x) {
  half <- qt(0.975, length(x) - 1) * sd(x) / sqrt(length(x))
  data.frame(y = mean(x), ymin = mean(x) - half, ymax = mean(x) + half)
}

set.seed(1)   # same random horizontal position of the dots at every run

p <- ggplot(good, aes(x = transition, y = rt_ms)) +
  geom_jitter(width = 0.12, height = 0, size = 1.2, colour = "grey65") +
  stat_summary(fun.data = mean_ci, geom = "pointrange", size = 0.6,
               linewidth = 0.9, colour = "#1F4E99",
               position = position_nudge(x = 0.28)) +
  scale_x_discrete(labels = c("single" = "Single rule",
                              "repeat" = "Mixed, repeat",
                              "switch" = "Mixed, switch")) +
  scale_y_continuous(breaks = seq(0, 2600, by = 200)) +
  labs(title = "Response times by type of trial",
       x = NULL, y = "Response time (ms)",
       caption = "Grey: correct trials. Blue: mean and 95% CI over trials.") +
  theme_classic(base_size = 11)

# One panel for each participant, if there is more than one
if (length(complete) > 1) p <- p + facet_wrap(~ participant)

ggsave("response_times.png", p, width = 6, height = 4, dpi = 300)
